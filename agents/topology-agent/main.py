"""Topology Agent main entry point"""
from fastapi import FastAPI

app = FastAPI(
    title="Topology Agent",
    description="Specialist agent for mapping service dependencies and blast radius via Kubernetes",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"message": "Topology Agent"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# TODO: Implement A2A agent capabilities
# TODO: Implement Kubernetes API queries
# TODO: Implement dependency mapping logic
