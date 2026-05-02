# A2A NOC Copilot — Development Setup Guide

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11 (for local development)
- Git

### Local Development (Using Docker Compose)

```bash
# Clone the repo
git clone https://github.com/j143/a2a-payments
cd a2a-payments

# Start all services
docker-compose up --build

# Services will be available at:
# - Backend API: http://localhost:8000
# - Orchestrator: http://localhost:8001
# - Metrics Agent: http://localhost:8002
# - Logs Agent: http://localhost:8003
# - Topology Agent: http://localhost:8004
# - Runbook Agent: http://localhost:8005
# - Prometheus: http://localhost:9090
# - Elasticsearch: http://localhost:9200
```

### Local Development (Without Docker)

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env

# Run services individually in separate terminals:

# Terminal 1: Backend
cd backend && uvicorn app.main:app --port 8000 --reload

# Terminal 2: Orchestrator
cd orchestrator && uvicorn app.main:app --port 8001 --reload

# Terminal 3: Metrics Agent
cd agents/metrics-agent && uvicorn app.main:app --port 8002 --reload

# (etc. for other agents)
```

## Project Structure

```
a2a-payments/
├── backend/              # Backend API server (FastAPI)
├── orchestrator/         # Hub-and-specialist orchestrator (A2A)
├── agents/               # Specialist agents
│   ├── metrics-agent/    # Prometheus query agent
│   ├── logs-agent/       # Elasticsearch query agent
│   ├── topology-agent/   # Kubernetes dependency agent
│   └── runbook-agent/    # Git runbook + LLM agent
├── tests/                # Test suite
├── deploy/               # Deployment configs (docker-compose, k8s)
├── frontend/             # React UI (Phase 2)
├── ARCHITECTURE.md       # Detailed architecture document
├── product.md            # Product vision and roadmap
├── requirements.txt      # Python dependencies
└── docker-compose.yml    # Local dev orchestration
```

## Phase 1 Milestones

- [ ] **Week 1**: A2A orchestrator scaffolding + mock metrics/logs agents
- [ ] **Week 2**: Implement incident intake and task delegation
- [ ] **Week 3**: Implement artifact fusion logic
- [ ] **Week 4**: End-to-end MVP test with 3–5 synthetic incidents

## Common Commands

```bash
# Run tests
pytest tests/ -v

# Run linting
black . && flake8 . && mypy .

# Build a specific service
docker-compose build backend

# View logs
docker-compose logs -f backend

# Stop all services
docker-compose down

# Clean up volumes
docker-compose down -v
```

## Next Steps

1. **Implement A2A protocol integration** in orchestrator and agents
2. **Create incident intake endpoint** in backend
3. **Build mock data sources** for Prometheus and Elasticsearch
4. **Implement artifact schema** and fusion logic
5. **Add WebSocket support** for live task board updates
6. **Write end-to-end test scenarios** with expected RCA outputs

## Documentation

- [Product Vision](./product.md)
- [Architecture](./ARCHITECTURE.md)
- [A2A Protocol](https://agent2agent.info/docs/introduction/)
- [A2A Python SDK](https://github.com/a2aproject/a2a-python)

## Support & Questions

See the main README for contribution guidelines and contact info.
