"""Orchestrator main entry point"""
from fastapi import FastAPI

app = FastAPI(
    title="A2A NOC Orchestrator",
    description="Hub agent coordinating specialist agents for incident triage and RCA",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"message": "A2A Orchestrator Agent"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# TODO: Implement A2A server endpoints
# TODO: Implement incident reception and task delegation
# TODO: Implement artifact fusion logic
