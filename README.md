# AI Agent Workflow Platform

A self-hosted, enterprise-grade AI Agent Workflow Platform with local LLMs, multi-tenancy, GPU optimization, and workflow orchestration.

## Features

✅ **Local LLM Support** - Mistral 7B, CodeLLaMA
✅ **Multi-Tenant Architecture** - Isolated data per tenant with RBAC
✅ **AI Agents** - ReAct-based agents with planning and execution
✅ **Workflow Orchestration** - DAG-based workflow execution
✅ **Website Chatbot** - Embed agents on any website
✅ **Billing & Analytics** - Usage tracking and monetization
✅ **Memory System** - Short-term (Redis) and long-term (Vector DB) memory
✅ **GPU-Aware** - GPU scheduling and load balancing
✅ **Enterprise-Ready** - RBAC, audit logs, security-first design

## System Requirements

### Hardware (Minimum for Production)
- Ubuntu 22.04 LTS or higher
- NVIDIA GPU (RTX 3090 / A100 / L40 or similar)
- 64 GB RAM
- 1 TB NVMe SSD

### Software
- Docker & Docker Compose
- NVIDIA CUDA 12.2
- NVIDIA Container Toolkit

## Quick Start

### 1. Setup Environment

```bash
# Clone repository
git clone https://github.com/yourrepo/ai-agent-platform.git
cd ai-agent-platform

# Copy environment file
cp backend/.env.example backend/.env

# Edit .env with your configuration
nano backend/.env
```

### 2. Install GPU Support

```bash
# Install NVIDIA drivers
sudo apt install -y nvidia-driver-535

# Install NVIDIA Container Toolkit
sudo apt install -y nvidia-container-toolkit
sudo systemctl restart docker

# Verify GPU access
docker run --rm --gpus all nvidia/cuda:12.2.0-base nvidia-smi
```

### 3. Start Services

```bash
# Build and start all services
docker compose -f docker/docker-compose.gpu.yml up -d

# Run database migrations
docker exec ai-platform-api alembic upgrade head

# Check logs
docker compose -f docker/docker-compose.gpu.yml logs -f api
```

### 4. Access Platform

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000

## Architecture

### Backend Stack
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Cache**: Redis
- **Message Queue**: Celery + Redis
- **Vector DB**: Qdrant
- **LLM Serving**: Local (Mistral, CodeLLaMA)
- **Task Scheduler**: APScheduler

### Frontend Stack
- **Framework**: Next.js 14
- **UI Library**: React + Tailwind CSS
- **Flow Editor**: React Flow
- **State**: Redux Toolkit
- **API Client**: Axios

### Services
1. **API Server** - FastAPI backend
2. **Celery Worker** - Async task execution
3. **LLM Server** - Mistral 7B inference
4. **PostgreSQL** - Primary database
5. **Redis** - Cache & message broker
6. **Qdrant** - Vector database
7. **Nginx** - Reverse proxy

## API Endpoints

### Authentication
```
POST /api/auth/register      - Register new user
POST /api/auth/login         - Login user
GET  /api/auth/me            - Get current user
```

### Agents
```
GET    /api/agents/                  - List agents
POST   /api/agents/                  - Create agent
GET    /api/agents/{id}              - Get agent details
PUT    /api/agents/{id}              - Update agent
DELETE /api/agents/{id}              - Delete agent
POST   /api/agents/{id}/execute      - Execute agent
```

### Workflows
```
GET    /api/workflows/               - List workflows
POST   /api/workflows/               - Create workflow
GET    /api/workflows/{id}           - Get workflow details
PUT    /api/workflows/{id}           - Update workflow
DELETE /api/workflows/{id}           - Delete workflow
POST   /api/workflows/{id}/execute   - Execute workflow
```

### Chat (Public)
```
POST /api/chat/                      - Send chat message
GET  /api/chat/health                - Health check
```

### Billing
```
GET  /api/billing/usage              - Get usage stats
GET  /api/billing/invoices           - List invoices
GET  /api/billing/plans              - Get available plans
```

### Analytics
```
GET  /api/analytics/events           - Get events
GET  /api/analytics/stats            - Get statistics
```

## Creating Agents

### Example: Simple Support Agent

```python
from app.agents.executor import ExecutorAgent
from app.skills.llm import LLMSkill
from app.skills.email import EmailSkill

# Create agent
agent = ExecutorAgent(
    agent_id="support-agent",
    name="Support Agent",
    skills=["llm", "email", "memory"],
    max_iterations=5,
    timeout_seconds=300
)

# Register skills
llm_skill = LLMSkill(llm_client, model_name="mistral-7b")
agent.register_skill("llm", llm_skill)

email_skill = EmailSkill(
    smtp_server="smtp.gmail.com",
    smtp_port=587,
    username="bot@example.com",
    password="password",
    from_email="bot@example.com"
)
agent.register_skill("email", email_skill)

# Execute
from app.agents.base import AgentContext

context = AgentContext(
    user_id="user123",
    tenant_id="tenant123",
    agent_id="support-agent",
    execution_id="exec123",
    goal="Help customer with their issue",
    input_text="My agent keeps crashing"
)

output, metadata = await agent.act(context)
print(output)
```

## Creating Workflows

Workflows are DAG-based orchestrations of agents:

```python
workflow = {
    "name": "Customer Support Flow",
    "agents": [
        {
            "id": "classifier",
            "agent_id": "classification-agent",
            "type": "agent"
        },
        {
            "id": "responder",
            "agent_id": "response-agent",
            "type": "agent"
        },
        {
            "id": "notify",
            "agent_id": "notification-agent",
            "type": "agent"
        }
    ],
    "edges": [
        {"from": "classifier", "to": "responder"},
        {"from": "responder", "to": "notify"}
    ],
    "parallel_execution": False
}
```

## Website Chatbot Embedding

Embed an agent on your website:

```html
<script src="https://yourapp.com/widget.js"
        data-agent="PUBLIC_KEY"
        data-position="bottom-right">
</script>
```

## Multi-Tenancy

Every resource is scoped to a tenant:

```python
# Users belong to one tenant
user.tenant_id = "tenant123"

# Agents belong to a tenant
agent.tenant_id = "tenant123"

# Queries are automatically filtered by tenant
agents = db.query(Agent).filter(Agent.tenant_id == tenant_id).all()
```

## RBAC (Role-Based Access Control)

Available roles:

- **OWNER**: Full access to tenant resources
- **ADMIN**: Can create, edit, and execute agents/workflows
- **VIEWER**: Read-only access
- **AGENT**: Service-to-service access

## Billing

Metrics tracked for billing:

1. **Tokens** - $0.001 per 1000 tokens
2. **Executions** - $0.01 per execution
3. **GPU Seconds** - $0.0001 per second
4. **API Calls** - $0.001 per call

Plans:

- **Starter** - $29/month (10k executions, 1M tokens)
- **Pro** - $99/month (100k executions, 10M tokens)
- **Enterprise** - Custom pricing

## Configuration

Edit `backend/.env`:

```env
# Database
DATABASE_URL=postgresql://user:pass@host/db

# LLM
MISTRAL_ENDPOINT=http://mistral:8001
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048

# GPU
GPU_DEVICE_IDS=0,1
GPU_MEMORY_FRACTION=0.8

# Security
SECRET_KEY=your-secret-key

# Billing
BILLING_ENABLED=true
DEFAULT_PLAN=starter
```

## Development

### Backend
```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload

# Run tests
pytest
```

### Frontend
```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build
```

## Monitoring

### Logs
```bash
# API logs
docker compose -f docker/docker-compose.gpu.yml logs -f api

# Worker logs
docker compose -f docker/docker-compose.gpu.yml logs -f worker

# LLM server logs
docker compose -f docker/docker-compose.gpu.yml logs -f mistral
```

### Health Checks
```bash
# API
curl http://localhost:8000/health

# Database
docker exec ai-platform-postgres pg_isready -U postgres

# Redis
docker exec ai-platform-redis redis-cli ping

# Vector DB
curl http://localhost:6333/health
```

## Backup & Restore

### Backup Database
```bash
docker exec ai-platform-postgres pg_dump -U postgres ai_agents > backup.sql
```

### Restore Database
```bash
cat backup.sql | docker exec -i ai-platform-postgres psql -U postgres
```

### Backup Models
```bash
docker cp ai-platform-mistral:/models ./models_backup
```

## Security

### Best Practices

1. **Change Secret Key** - Update `SECRET_KEY` in `.env`
2. **Enable HTTPS** - Use Let's Encrypt certificates
3. **Strong Passwords** - PostgreSQL and Redis passwords
4. **Network Security** - Restrict inbound traffic
5. **API Keys** - Rotate regularly
6. **Audit Logs** - Review regularly
7. **Backup Strategy** - Daily automated backups

## Troubleshooting

### GPU Not Detected
```bash
# Check NVIDIA drivers
nvidia-smi

# Check container toolkit
docker run --rm --gpus all nvidia/cuda:12.2.0-base nvidia-smi
```

### Out of Memory
```bash
# Reduce batch size in config
LLM_BATCH_SIZE=1

# Reduce max tokens
LLM_MAX_TOKENS=1024

# Reduce GPU memory fraction
GPU_MEMORY_FRACTION=0.6
```

### Database Connection Issues
```bash
# Check PostgreSQL
docker exec ai-platform-postgres pg_isready -U postgres

# Check password
docker exec -it ai-platform-postgres psql -U postgres -c "\l"
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file

## Support

- Documentation: https://docs.aiagentzd.com
- Issues: https://github.com/yourrepo/issues
- Discussions: https://github.com/yourrepo/discussions

## Roadmap

- [ ] Multi-GPU support with distributed inference
- [ ] Advanced memory management (hierarchical)
- [ ] Tool use and plugin system
- [ ] Real-time streaming responses
- [ ] Advanced monitoring dashboard
- [ ] Kubernetes deployment
- [ ] GraphQL API
- [ ] Multi-language support
