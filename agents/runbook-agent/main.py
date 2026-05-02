"""Runbook Agent main entry point"""
from fastapi import FastAPI

app = FastAPI(
    title="Runbook Agent",
    description="Specialist agent for runbook search and remediation suggestions via Git + LLM",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"message": "Runbook Agent"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# TODO: Implement A2A agent capabilities
# TODO: Implement Git runbook search
# TODO: Implement LLM-based runbook matching
# TODO: Implement remediation suggestion logic
