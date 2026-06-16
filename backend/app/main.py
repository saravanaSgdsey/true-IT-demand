from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.database import engine, Base
from app.routers import demands, deduplication, scoring, brd
import os
from dotenv import load_dotenv

load_dotenv()

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ITDM - AI Demand Management",
    description="AI-Assisted IT Demand Management Platform with Deduplication, DPI Scoring, and BRD Generation",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(demands.router, prefix="/api")
app.include_router(deduplication.router, prefix="/api")
app.include_router(scoring.router, prefix="/api")
app.include_router(brd.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "ITDM AI Platform API is running", "docs": "/api/docs"}


@app.get("/api/health")
def health():
    return {"status": "healthy", "version": "1.0.0"}
