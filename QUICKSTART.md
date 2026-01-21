# AI Agent Platform - Quick Start Guide

## Current Status
✓ Docker Compose configuration fixed and validated
✓ Docker images are building (this may take 5-10 minutes on first build)
✓ All services configured and ready to start

## What's Happening Now
Docker is currently building the API image with all Python dependencies. This is normal on first startup.

You can monitor the build progress with:
```bash
cd C:\Users\stane\projj\ai-agent-platform\docker
docker compose -f docker-compose.yml logs -f api
```

## Once Build Completes

The following services will be available:

- **PostgreSQL**: localhost:5432
  - Username: postgres  
  - Password: postgres
  - Database: ai_agents

- **Redis**: localhost:6379

- **Qdrant Vector DB**: localhost:6333  

- **API Server**: http://localhost:8000
  - Docs: http://localhost:8000/docs
  - ReDoc: http://localhost:8000/redoc

- **Nginx Proxy**: http://localhost:80 (or https://localhost:443)

## First-Time Setup

Once containers are running, run migrations:
```bash
docker compose -f docker-compose.yml exec api alembic upgrade head
```

## Useful Commands

Check service status:
```bash
docker compose -f docker-compose.yml ps
```

View logs:
```bash
docker compose -f docker-compose.yml logs -f
```

Stop all services:
```bash
docker compose -f docker-compose.yml down
```

Clean everything (careful!):
```bash
docker compose -f docker-compose.yml down -v
```

## Troubleshooting

If build hangs, you can view build logs in real-time:
```bash
docker compose -f docker-compose.yml build api --progress=plain
```

If containers fail to start, check logs:
```bash
docker compose -f docker-compose.yml logs api
```

## Next Steps After Startup

1. Create admin user
2. Configure LLM endpoints  
3. Create first agent
4. Test workflow execution
5. Access dashboard at http://localhost

---
**Note**: First build typically takes 5-10 minutes. Subsequent builds are much faster due to caching.
