# A2A NOC Copilot — Architecture

## Overview

A2A NOC Copilot is a multi-agent incident coordination platform for telecom and cloud operations. It uses the Agent2Agent (A2A) protocol to orchestrate specialized agents for triage, correlation, RCA, and action recommendations, turning fragmented alarms, metrics, and logs into evidence-backed incident summaries.

## System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                      Operator / UI Layer                       │
│  (Incident workspace, evidence view, task board, approvals)    │
└────────────────────────────┬────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    Backend API Server                            │
│              (FastAPI, incident intake, websockets)             │
└────────────┬──────────────────────────────────┬─────────────────┘
             │                                  │
  ┌──────────▼─────────────────┐   ┌──────────▼──────────────────┐
  │  A2A Orchestrator Agent     │   │    Incident Persistence     │
  │  (Hub-and-specialists)      │   │  (PostgreSQL + Redis)       │
  │  - Discovers agents         │   │                             │
  │  - Delegates tasks          │   └─────────────────────────────┘
  │  - Streams updates          │
  │  - Fuses artifacts          │
  └──────┬───────────────────────┘
         │
         │ A2A Protocol (Agent Cards, Tasks, Artifacts)
         │
    ┌────┴─────────────────────────────────────────────────┐
    │                                                       │
┌───▼──────────────┐ ┌──────────────┐ ┌──────────────────┐ ┌──────────────────┐
│ Metrics Agent    │ │  Logs Agent  │ │ Topology Agent   │ │ Runbook Agent    │
│  (Prometheus)    │ │ (Elastic)    │ │ (Kubernetes)     │ │ (Git + LLM)      │
└──────────────────┘ └──────────────┘ └──────────────────┘ └──────────────────┘
    │                    │                    │                    │
    └────┬───────────────┬────────────────────┬────────────────────┘
         │
    ┌────▼─────────────────────────────────────┐
    │   External Data Sources & Integrations    │
    │  (Prometheus, Grafana, ELK, K8s APIs)    │
    └───────────────────────────────────────────┘
```

## Component Details

### 1. Backend API Server (`/backend`)
- **Framework**: FastAPI
- **Responsibilities**:
  - Incident intake (alert text, webhooks, pasted bundles)
  - WebSocket support for live task board streaming
  - REST API for incident history and artifact retrieval
  - Authentication & authorization stubs (Phase 5)
- **Dependencies**: Python 3.10+, FastAPI, Uvicorn, Pydantic, SQLAlchemy

### 2. A2A Orchestrator Agent (`/orchestrator`)
- **Framework**: A2A Protocol + a2a-python SDK
- **Responsibilities**:
  - Receives incident from backend
  - Discovers specialist agents via Agent Cards
  - Creates parallel tasks for metrics, logs, topology queries
  - Streams task status updates back to backend
  - Fuses agent artifacts into final RCA report with evidence, confidence, blast radius
- **Deployment**: Single FastAPI server exposing A2A endpoints
- **Key files**:
  - `main.py` – A2A server entry point
  - `orchestrator.py` – Incident coordination logic
  - `artifact_fusion.py` – Combines agent outputs into final report

### 3. Specialist Agents (`/agents/<agent-type>`)
Each agent is a standalone A2A-compliant service:

#### 3a. Metrics Agent (`/agents/metrics-agent`)
- **Integration**: Prometheus PromQL
- **Capabilities**:
  - Query error rates, latency, CPU, memory, disk
  - Detect anomalies (spike, drop, baseline deviation)
  - Time-series correlation across services
- **Implementation**: Python + `prometheus-client`, `numpy` for baseline detection

#### 3b. Logs Agent (`/agents/logs-agent`)
- **Integration**: Elasticsearch/OpenSearch or raw log files
- **Capabilities**:
  - Full-text search and filter by service, error type, timestamp
  - Extract error patterns and stack traces
  - Correlation with incident start time
- **Implementation**: Python + `opensearchpy` or `elasticsearch-py`

#### 3c. Topology Agent (`/agents/topology-agent`)
- **Integration**: Kubernetes API, service mesh (optional: Istio)
- **Capabilities**:
  - Map service dependencies and blast radius
  - Track deployments and config changes near incident time
  - Return pod/node/service status
- **Implementation**: Python + `kubernetes` client

#### 3d. Runbook Agent (`/agents/runbook-agent`)
- **Integration**: Git repository + LLM semantic search
- **Capabilities**:
  - Search runbooks for similar past incidents
  - Suggest remediation steps
  - Generate post-incident report template
- **Implementation**: Python + LangChain or native LLM calls

### 4. Data Layer (`/backend/db`)
- **PostgreSQL**: Incident metadata, agent registry, audit trail
- **Redis**: Task state, caching (metrics summaries, runbook cache)
- **Artifact Store**: JSON blobs in DB (MVP) or S3 (Phase 3+)

### 5. Frontend (`/frontend`, Phase 2)
- **Framework**: React + TypeScript
- **Key Views**:
  - Incident intake form
  - Live task board (agent status, estimated time)
  - Incident evidence panel (metrics charts, log snippets, topology map)
  - Final RCA report with confidence indicators
- **Connection**: WebSocket to backend for live updates

## Data Flow

### Phase 1 MVP Flow (Single Incident)

```
1. Operator pastes alert or sends webhook
   └─> Backend API receives incident text
       
2. Backend creates incident record, publishes to Orchestrator
   └─> Orchestrator Agent receives incident
       
3. Orchestrator queries Agent Registry (A2A Agent Cards)
   └─> Discovers Metrics, Logs, Topology, Runbook agents
       
4. Orchestrator delegates 4 parallel A2A tasks
   ├─> Metrics Agent: query anomalies in past 30min
   ├─> Logs Agent: search error logs since incident start
   ├─> Topology Agent: fetch affected services and dependencies
   └─> Runbook Agent: find similar incidents
       
5. Backend streams task status to WebSocket client
   └─> UI shows "Querying metrics...", "Searching logs...", etc.
   
6. Agents complete, return artifacts (JSON with findings)
   └─> Orchestrator fuses artifacts
       
7. Orchestrator produces final RCA:
   {
     "summary": "Elevated error rate in payment-processor service",
     "suspected_cause": "Database connection pool exhaustion",
     "impacted_systems": ["payment-processor", "notification-service"],
     "evidence": [ { "agent": "Metrics", "finding": "99th latency +200ms" } ],
     "confidence": 0.78,
     "recommended_actions": ["Restart payment-processor", "Check DB pool config"]
   }
   
8. Backend stores RCA, notifies operator via UI / Slack
```

## Tech Stack Summary

| Layer | Component | Technology | Rationale |
|-------|-----------|-----------|-----------|
| **Protocol** | Agent Communication | A2A Protocol + a2a-python | Protocol-native, standard, extensible |
| **Backend** | API Server | FastAPI | Async, streaming, fast to develop |
| **Backend** | Orchestration | A2A Orchestrator Agent | Coordinates specialist agents |
| **Backend** | Database | PostgreSQL + Redis | Relational + cache for performance |
| **Agents** | Metrics | Prometheus + Python | Standard in cloud-native ops |
| **Agents** | Logs | Elasticsearch/OpenSearch + Python | Industry standard log aggregation |
| **Agents** | Topology | Kubernetes API + Python | K8s-native, multi-cloud ready |
| **Agents** | Runbook | Git + LLM | GitOps-aligned, low overhead |
| **Container** | Deployment | Docker + Docker Compose (MVP) | Local dev and staging |
| **Container** | Orchestration | Kubernetes manifests (Phase 3+) | Production scale |
| **Frontend** | UI | React + TypeScript (Phase 2) | Modern, component-driven |

## Deployment Model

### MVP (Single Machine / Dev Environment)
```
docker-compose.yml:
  - backend (FastAPI)
  - orchestrator (A2A server)
  - metrics-agent
  - logs-agent
  - topology-agent
  - runbook-agent
  - postgres
  - redis
  - prometheus (mock or real)
  - elasticsearch (mock or real)
```

### Phase 2+ (Kubernetes)
- Backend: Deployment + Service
- Each agent: Deployment + Service
- PostgreSQL: StatefulSet or managed service
- Redis: Deployment or managed cache
- Prometheus/Elasticsearch: External or in-cluster

## API Contracts

### Backend → Orchestrator
```
POST /a2a/incidents
{
  "incident_id": "INC-12345",
  "alert_text": "Payment service error rate > 5%",
  "timestamp": "2026-05-02T14:30:00Z",
  "metadata": { "service": "payment-processor" }
}
```

### Orchestrator → Specialist Agent (A2A Task)
```
{
  "task_type": "query_metrics",
  "incident_id": "INC-12345",
  "parameters": {
    "service": "payment-processor",
    "look_back": "30m",
    "metrics": ["error_rate", "p99_latency"]
  }
}
```

### Agent → Orchestrator (Artifact)
```
{
  "agent_id": "metrics-agent-1",
  "task_id": "task-xyz",
  "status": "completed",
  "artifact": {
    "type": "metrics_findings",
    "findings": [
      { "metric": "error_rate", "value": 7.2, "baseline": 0.5, "direction": "up" }
    ],
    "confidence": 0.95
  }
}
```

### Orchestrator → Backend (Final RCA)
```
{
  "incident_id": "INC-12345",
  "rca": {
    "summary": "Payment processor overload",
    "suspected_cause": "Concurrent requests spiked 10x",
    "impacted_systems": ["payment-processor", "notification-service"],
    "evidence": [...],
    "confidence": 0.78,
    "recommended_actions": [...]
  },
  "artifacts_received": {
    "metrics": { timestamp, data },
    "logs": { timestamp, data },
    "topology": { timestamp, data },
    "runbook": { timestamp, data }
  }
}
```

## Development Phases & Milestones

| Phase | Scope | Tech Additions |
|-------|-------|-----------------|
| **0** | Validation | Scenario docs, user journey, agent map |
| **1** | MVP | A2A orchestrator, 4 specialist agents, basic artifacts |
| **2** | UX Layer | React frontend, WebSocket live updates, confidence scoring |
| **3** | Integrations | Prometheus direct, Grafana, Alertmanager, ELK connectors |
| **4** | Actionability | Change correlation, remediation approval, post-incident reports |
| **5** | Enterprise | RBAC, multi-tenancy, audit, model routing, billing |

## Testing Strategy

- **Unit tests**: Agent logic, artifact fusion, API handlers (pytest)
- **Integration tests**: A2A task flow, end-to-end incident (pytest + mock data)
- **E2E scenarios**: 10 realistic incident scenarios with expected RCA outputs
- **Load**: Async metrics queries, stress test with concurrent incidents

## Security & Audit (MVP → Phase 5)

- **MVP**: No auth (dev only)
- **Phase 2**: Basic API key
- **Phase 5**: OAuth2/OIDC, RBAC, encrypted artifact storage, audit logging

## Known Limitations & Future Work

1. **MVP knows no real integrations**: Uses mock Prometheus/Elasticsearch data
2. **No feedback loop**: Operators cannot mark RCA as wrong/incomplete
3. **Single incident at a time**: No correlation across multiple incidents
4. **No runbook execution**: Only suggestions, no approval-based automation
5. **No ML-driven anomaly detection**: Uses simple baseline math
