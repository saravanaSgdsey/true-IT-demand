"""
DPI Scoring AI Agent
Scores IT demands on six dimensions of the Demand Prioritization Index (DPI):
  1. Strategic Alignment    (weight: 25%)
  2. Financial Value / ROI  (weight: 20%)
  3. Risk Impact            (weight: 20%)
  4. Urgency                (weight: 15%)
  5. Resource Feasibility   (weight: 10%)
  6. Technical Feasibility  (weight: 10%)

Overall DPI score: 0–100 (weighted)
"""
import json
import os
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()


DIMENSION_WEIGHTS = {
    "strategic_alignment": 0.25,
    "financial_value": 0.20,
    "risk_impact": 0.20,
    "urgency": 0.15,
    "resource_feasibility": 0.10,
    "technical_feasibility": 0.10,
}

DPI_TIERS = {
    "Tier 1 - Priority": (75, 100),
    "Tier 2 - Standard": (45, 74),
    "Tier 3 - Deferred": (0, 44),
}

ACTION_THRESHOLDS = {
    "Fast-track": 85,
    "Approve": 65,
    "Defer": 40,
    "Reject": 0,
}


class DPIScoringAgent:
    def __init__(self):
        self.client = AzureOpenAI(
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01"),
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
        )
        self.chat_model = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")

    def _determine_tier(self, score: float) -> str:
        for tier, (low, high) in DPI_TIERS.items():
            if low <= score <= high:
                return tier
        return "Tier 3 - Deferred"

    def _determine_action(self, score: float, scores: dict) -> tuple:
        if score >= ACTION_THRESHOLDS["Fast-track"]:
            action = "Fast-track"
            rationale = (
                f"Exceptional DPI score of {score:.1f}/100. The demand scores highly across strategic alignment "
                f"({scores['strategic_alignment']:.1f}/10) and financial value ({scores['financial_value']:.1f}/10). "
                "Recommend immediate fast-track approval and resource allocation."
            )
        elif score >= ACTION_THRESHOLDS["Approve"]:
            action = "Approve"
            rationale = (
                f"Strong DPI score of {score:.1f}/100. The demand demonstrates clear business value and strategic fit. "
                "Recommend approval in the next planning cycle."
            )
        elif score >= ACTION_THRESHOLDS["Defer"]:
            action = "Defer"
            rationale = (
                f"Moderate DPI score of {score:.1f}/100. While the demand has merit, current resource constraints "
                "and lower strategic priority suggest deferring to the next review period."
            )
        else:
            action = "Reject"
            rationale = (
                f"Low DPI score of {score:.1f}/100. The demand does not meet minimum threshold for investment. "
                "Recommend rejection with feedback for resubmission with stronger business case."
            )
        return action, rationale

    def score_demand_with_llm(self, demand: dict) -> dict:
        """Use LLM to analyze and score the demand on all 6 DPI dimensions."""

        prompt = f"""You are an expert IT Demand Management strategist. Evaluate the following IT demand request and score it on the six Demand Prioritization Index (DPI) dimensions.

DEMAND DETAILS:
Title: {demand['title']}
Description: {demand['description']}
Department: {demand['department']}
Business Unit: {demand.get('business_unit', 'Not specified')}
Project Type: {demand.get('project_type', 'Not specified')}
Business Problem: {demand.get('business_problem', 'Not specified')}
Expected Outcome: {demand.get('expected_outcome', 'Not specified')}
Estimated Budget: ${demand.get('estimated_budget', 'Not specified'):,}
Estimated Effort: {demand.get('estimated_effort_days', 'Not specified')} days
Affected Users: {demand.get('affected_users', 'Not specified')}

SCORING DIMENSIONS (score each 1-10, where 10 is highest/best):

1. STRATEGIC ALIGNMENT (weight 25%): How well does this demand align with organizational strategic objectives, digital transformation goals, and long-term vision? Consider: explicit strategic goal linkage, corporate priority programs, competitive positioning.

2. FINANCIAL VALUE / ROI (weight 20%): What is the financial return on investment? Consider: cost savings, revenue generation, efficiency gains, budget size relative to benefit, payback period.

3. RISK IMPACT (weight 20%): What is the risk to the business if this demand is NOT addressed? Consider: compliance risk, operational risk, security exposure, regulatory penalties, business continuity.

4. URGENCY (weight 15%): How time-sensitive is this demand? Consider: regulatory deadlines, contractual obligations, competitive pressure, dependencies with other projects.

5. RESOURCE FEASIBILITY (weight 10%): How feasible is it to resource this demand given current organizational capacity? Consider: availability of skilled staff, vendor availability, competing priorities.

6. TECHNICAL FEASIBILITY (weight 10%): How technically achievable is this demand given current technology landscape? Consider: technical complexity, existing infrastructure compatibility, technology readiness, dependencies.

Respond in this EXACT JSON format:
{{
  "scores": {{
    "strategic_alignment": <1-10>,
    "financial_value": <1-10>,
    "risk_impact": <1-10>,
    "urgency": <1-10>,
    "resource_feasibility": <1-10>,
    "technical_feasibility": <1-10>
  }},
  "rationales": {{
    "strategic_alignment": "<2-3 sentence rationale>",
    "financial_value": "<2-3 sentence rationale>",
    "risk_impact": "<2-3 sentence rationale>",
    "urgency": "<2-3 sentence rationale>",
    "resource_feasibility": "<2-3 sentence rationale>",
    "technical_feasibility": "<2-3 sentence rationale>"
  }},
  "executive_summary": "<3-4 sentence overall assessment of this demand's priority and value>"
}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an expert IT Demand Management strategist. "
                            "Score demands objectively based on the provided information. "
                            "Always respond with valid JSON only."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            print(f"DPI scoring LLM error: {e}. Using rule-based fallback scoring.")
            return self._rule_based_scoring(demand)

    def _rule_based_scoring(self, demand: dict) -> dict:
        """Fallback scoring when LLM is unavailable."""
        budget = demand.get("estimated_budget", 0) or 0
        users = demand.get("affected_users", 0) or 0
        effort = demand.get("estimated_effort_days", 90) or 90
        project_type = demand.get("project_type", "").lower()

        # Heuristic scoring
        strategic = 6.0
        financial = min(10, max(1, 5 + (budget / 200000)))
        risk = 7.0 if "compliance" in project_type else 5.0
        urgency = 6.0
        resource = max(1, 8 - (effort / 90))
        technical = 5.0 if "integration" in project_type else 7.0

        return {
            "scores": {
                "strategic_alignment": strategic,
                "financial_value": financial,
                "risk_impact": risk,
                "urgency": urgency,
                "resource_feasibility": round(resource, 1),
                "technical_feasibility": technical
            },
            "rationales": {
                "strategic_alignment": "Automated assessment based on demand metadata.",
                "financial_value": f"Estimated budget of ${budget:,.0f} with {users} affected users.",
                "risk_impact": "Risk assessed based on project type and scope.",
                "urgency": "Urgency assessed from expected timeline.",
                "resource_feasibility": f"Estimated effort of {effort} days considered.",
                "technical_feasibility": "Technical complexity estimated from project type."
            },
            "executive_summary": f"Automated scoring applied for '{demand['title']}'. Manual review recommended for accurate prioritization."
        }

    def calculate_dpi(self, scores: dict) -> float:
        """Calculate weighted DPI score (0-100 scale)."""
        weighted_sum = sum(
            scores[dim] * DIMENSION_WEIGHTS[dim]
            for dim in DIMENSION_WEIGHTS
        )
        # Convert from 10-scale to 100-scale
        return round(weighted_sum * 10, 2)

    def run(self, demand: dict) -> dict:
        """Main entry point for the DPI Scoring Agent."""
        # Get LLM analysis and scores
        llm_result = self.score_demand_with_llm(demand)
        scores = llm_result["scores"]
        rationales = llm_result["rationales"]

        # Calculate weighted DPI score
        dpi_score = self.calculate_dpi(scores)
        dpi_category = self._determine_tier(dpi_score)
        suggested_action, action_rationale = self._determine_action(dpi_score, scores)

        return {
            "strategic_alignment": scores["strategic_alignment"],
            "financial_value": scores["financial_value"],
            "risk_impact": scores["risk_impact"],
            "urgency": scores["urgency"],
            "resource_feasibility": scores["resource_feasibility"],
            "technical_feasibility": scores["technical_feasibility"],
            "dpi_score": dpi_score,
            "dpi_category": dpi_category,
            "strategic_alignment_rationale": rationales["strategic_alignment"],
            "financial_value_rationale": rationales["financial_value"],
            "risk_impact_rationale": rationales["risk_impact"],
            "urgency_rationale": rationales["urgency"],
            "resource_feasibility_rationale": rationales["resource_feasibility"],
            "technical_feasibility_rationale": rationales["technical_feasibility"],
            "suggested_action": suggested_action,
            "suggested_action_rationale": action_rationale,
            "agent_summary": llm_result["executive_summary"]
        }
