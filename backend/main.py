"""Backend main entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="A2A NOC Copilot API",
    description="Backend API for A2A NOC Copilot incident coordination",
    version="0.1.0"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "A2A NOC Copilot Backend API"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# TODO: Add incident intake endpoint
# TODO: Add WebSocket endpoint for live task updates
# TODO: Add incident history retrieval
