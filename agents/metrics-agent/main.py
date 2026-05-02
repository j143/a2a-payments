"""Metrics Agent main entry point"""
from fastapi import FastAPI

app = FastAPI(
    title="Metrics Agent",
    description="Specialist agent for querying and correlating metrics from Prometheus",
    version="0.1.0"
)

@app.get("/")
async def root():
    return {"message": "Metrics Agent"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# TODO: Implement A2A agent capabilities
# TODO: Implement Prometheus query methods
# TODO: Implement anomaly detection logic
