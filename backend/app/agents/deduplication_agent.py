"""
De-Duplication AI Agent
Analyzes incoming demands against existing demands to detect duplicates
using semantic similarity (embeddings) and LLM analysis.
"""
import json
import os
import numpy as np
from typing import List, Optional, Tuple
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()


class DeduplicationAgent:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        )
        self.chat_model = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
        self.embedding_model = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-ada-002")
        self.similarity_threshold = 0.85  # Cosine similarity threshold for duplicate detection

    def get_embedding(self, text: str) -> List[float]:
        """Get embedding vector for a text using Azure OpenAI."""
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            # Fallback: generate a simple hash-based mock embedding for dev/testing
            print(f"Embedding API error: {e}. Using mock embedding.")
            return self._mock_embedding(text)

    def _mock_embedding(self, text: str) -> List[float]:
        """Generate a deterministic mock embedding for testing without API."""
        import hashlib
        hash_val = hashlib.md5(text.encode()).hexdigest()
        np.random.seed(int(hash_val[:8], 16) % (2**31))
        return np.random.randn(1536).tolist()

    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        a = np.array(vec1)
        b = np.array(vec2)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))

    def find_similar_demands(
        self,
        new_demand_embedding: List[float],
        existing_demands: List[dict]
    ) -> List[dict]:
        """Find demands similar to the new one based on embeddings."""
        similar = []
        for demand in existing_demands:
            if demand.get("embedding_vector"):
                try:
                    existing_vec = json.loads(demand["embedding_vector"])
                    sim = self.cosine_similarity(new_demand_embedding, existing_vec)
                    if sim >= 0.60:  # Return anything above 60% for analysis
                        similar.append({
                            "demand_id": demand["demand_id"],
                            "title": demand["title"],
                            "description": demand["description"][:300],
                            "department": demand["department"],
                            "status": demand["status"],
                            "similarity_score": round(sim, 4)
                        })
                except (json.JSONDecodeError, ValueError):
                    continue
        # Sort by similarity descending
        similar.sort(key=lambda x: x["similarity_score"], reverse=True)
        return similar[:5]  # Return top 5

    def analyze_duplicates_with_llm(
        self,
        new_demand: dict,
        similar_demands: List[dict]
    ) -> dict:
        """Use LLM to perform deep analysis of potential duplicates."""
        if not similar_demands:
            return {
                "is_duplicate": False,
                "duplicate_of_demand_id": None,
                "similarity_score": 0.0,
                "duplicate_reason": None,
                "agent_analysis": "No similar demands found. This appears to be a unique demand.",
                "similar_demands": []
            }

        similar_text = "\n".join([
            f"  - [{d['demand_id']}] {d['title']} (Dept: {d['department']}, Similarity: {d['similarity_score']:.0%})\n"
            f"    Description: {d['description'][:200]}..."
            for d in similar_demands
        ])

        prompt = f"""You are an expert IT Demand Management analyst. Analyze the following NEW demand against potentially similar EXISTING demands to determine if it is a duplicate.

NEW DEMAND:
Title: {new_demand['title']}
Description: {new_demand['description']}
Department: {new_demand['department']}
Business Problem: {new_demand.get('business_problem', 'Not specified')}
Expected Outcome: {new_demand.get('expected_outcome', 'Not specified')}

SIMILAR EXISTING DEMANDS (by semantic similarity):
{similar_text}

INSTRUCTIONS:
1. Analyze whether the new demand is a TRUE DUPLICATE (same business need, same problem, same solution) or merely SIMILAR (overlapping but distinct needs).
2. A demand is duplicate if: same core business problem, same requested solution, same scope — just submitted again.
3. A demand is NOT duplicate if: same technology area but different business unit, different scope, different problem statement.

Respond in this EXACT JSON format:
{{
  "is_duplicate": true/false,
  "duplicate_of_demand_id": "DMD-XXX or null",
  "confidence": 0.0-1.0,
  "duplicate_reason": "Brief reason if duplicate, else null",
  "analysis": "Detailed analysis explaining your reasoning (2-3 paragraphs)",
  "recommendation": "MERGE_WITH_EXISTING / MARK_AS_DUPLICATE / PROCEED_AS_NEW / NEEDS_CLARIFICATION"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": "You are an expert IT Demand Management deduplication analyst. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"LLM analysis error: {e}. Using similarity-based fallback.")
            top = similar_demands[0]
            is_dup = top["similarity_score"] >= self.similarity_threshold
            result = {
                "is_duplicate": is_dup,
                "duplicate_of_demand_id": top["demand_id"] if is_dup else None,
                "confidence": top["similarity_score"],
                "duplicate_reason": f"High semantic similarity ({top['similarity_score']:.0%}) with existing demand {top['demand_id']}" if is_dup else None,
                "analysis": f"Automated similarity analysis found {len(similar_demands)} similar demand(s). Top match: {top['title']} with {top['similarity_score']:.0%} similarity. {'Flagged as duplicate based on similarity threshold.' if is_dup else 'Similarity below duplicate threshold - treating as unique demand.'}",
                "recommendation": "MARK_AS_DUPLICATE" if is_dup else "PROCEED_AS_NEW"
            }

        return {
            "is_duplicate": result.get("is_duplicate", False),
            "duplicate_of_demand_id": result.get("duplicate_of_demand_id"),
            "similarity_score": result.get("confidence", 0.0),
            "duplicate_reason": result.get("duplicate_reason"),
            "agent_analysis": result.get("analysis", "Analysis not available."),
            "similar_demands": similar_demands,
            "recommendation": result.get("recommendation", "PROCEED_AS_NEW")
        }

    def run(self, new_demand: dict, existing_demands: List[dict]) -> dict:
        """Main entry point for the Deduplication Agent."""
        # Step 1: Generate embedding for new demand
        demand_text = f"{new_demand['title']} {new_demand['description']} {new_demand.get('business_problem', '')} {new_demand.get('expected_outcome', '')}"
        embedding = self.get_embedding(demand_text)

        # Step 2: Find similar demands using vector similarity
        similar_demands = self.find_similar_demands(embedding, existing_demands)

        # Step 3: Deep LLM analysis on similar candidates
        result = self.analyze_duplicates_with_llm(new_demand, similar_demands)
        result["embedding_vector"] = json.dumps(embedding)
        return result
