# ITDM AI Platform — IT Demand Management with AI Agents

## Overview

A full-stack web application for **AI-Assisted IT Demand Management** with three automated AI Agent workflows:

| Use Case | Agent | Description |
|----------|-------|-------------|
| UC1 | **De-Duplication AI Agent** | Semantic similarity + LLM to detect and flag duplicate demands |
| UC2 | **DPI Scoring AI Agent** | Scores demands on 6 dimensions, produces Demand Prioritization Index |
| UC3 | **BRD Generator AI Agent** | Generates 14-section Business Requirements Documents |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite + Tailwind CSS + Recharts |
| Backend | Python FastAPI + SQLAlchemy |
| Database | SQLite (file: `backend/itdm.db`) |
| AI Agents | Azure OpenAI (GPT-4o + text-embedding-ada-002) |
| Auth | N/A (add as needed) |

---

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- Azure OpenAI resource with GPT-4o and text-embedding-ada-002 deployments

### 1. Configure Environment

Edit `.env` in the project root with your Azure OpenAI credentials:
```
AZURE_OPENAI_API_KEY=your_key_here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002
```

### 2. One-Time Setup
```powershell
.\setup.ps1
```

### 3. Start the Application

**Terminal 1 — Backend:**
```powershell
.\start_backend.ps1
```

**Terminal 2 — Frontend:**
```powershell
.\start_frontend.ps1
```

### 4. Access the App
- **Web App**: http://localhost:5173
- **API Docs**: http://localhost:8000/api/docs

---

## Application Workflow

```
[Demand Intake] → [De-Duplication Agent] → [DPI Scoring Agent] → [BRD Generator Agent]
      ↓                     ↓                       ↓                      ↓
  Submit form         Semantic embed           6 dimensions            14 BRD sections
  w/ business       + cosine similarity       weighted score          AI-generated per
  case details      + LLM deep analysis       (0-100 DPI)             demand context
```

---

## DPI Scoring Dimensions

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Strategic Alignment | 25% | Alignment with org strategy & goals |
| Financial Value / ROI | 20% | Financial return, cost savings |
| Risk Impact | 20% | Business risk if demand not addressed |
| Urgency | 15% | Time criticality, deadlines |
| Resource Feasibility | 10% | Team capacity & skills available |
| Technical Feasibility | 10% | Technical complexity & readiness |

**DPI Categories:**
- **Tier 1** (75–100): Fast-track / Approve
- **Tier 2** (45–74): Approve / standard pipeline
- **Tier 3** (0–44): Defer / Reject

---

## Project Structure

```
ITDM Project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry
│   │   ├── database.py          # SQLite connection
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── agents/
│   │   │   ├── deduplication_agent.py   # UC1: Dedup AI Agent
│   │   │   ├── dpi_scoring_agent.py     # UC2: DPI Scoring AI Agent
│   │   │   └── brd_generator_agent.py  # UC3: BRD Generator AI Agent
│   │   └── routers/
│   │       ├── demands.py       # Demand CRUD + dashboard
│   │       ├── deduplication.py # Dedup endpoints
│   │       ├── scoring.py       # DPI scoring endpoints
│   │       └── brd.py           # BRD generation endpoints
│   ├── seed_data.py             # Synthetic data seeder (16 demands)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Dashboard.jsx    # Overview + KPIs
│       │   ├── DemandIntake.jsx # 3-step intake form
│       │   ├── Deduplication.jsx# UC1 workflow
│       │   ├── DPIScoring.jsx   # UC2 workflow + leaderboard
│       │   └── BRDGenerator.jsx # UC3 workflow + BRD viewer
│       └── components/
│           ├── Sidebar.jsx
│           ├── DPIRadarChart.jsx
│           └── StatusBadge.jsx
├── .env                         # Azure OpenAI config (edit this)
├── setup.ps1                    # One-time setup script
├── start_backend.ps1
└── start_frontend.ps1
```

---

## Fallback Mode (No Azure OpenAI)

The AI agents include intelligent fallbacks:
- **Dedup Agent**: Uses cosine similarity of mock embeddings (hash-based, deterministic)
- **DPI Agent**: Uses rule-based scoring from demand metadata (budget, effort, type)
- **BRD Agent**: Uses professional template-based generation

The app is fully functional without an Azure OpenAI key for testing.
