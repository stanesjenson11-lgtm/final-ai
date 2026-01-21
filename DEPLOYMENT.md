# Deployment Guide

## Pre-Deployment Checklist

- [ ] GPU drivers installed (nvidia-driver-535+)
- [ ] NVIDIA Container Toolkit installed
- [ ] Docker & Docker Compose installed
- [ ] Domain name configured
- [ ] SSL certificates ready (or Let's Encrypt setup)
- [ ] Backup strategy planned
- [ ] Monitoring/alerting configured

## Step 1: Server Setup (Ubuntu 22.04 LTS)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y \
  docker.io \
  docker-compose \
  git \
  curl \
  wget \
  htop \
  nvtop

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Install NVIDIA GPU support
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.0-1_all.deb
sudo dpkg -i cuda-keyring_1.0-1_all.deb
sudo apt-get update
sudo apt-get -y install cuda-toolkit-12-2

# Install NVIDIA Container Toolkit
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | \
  sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-container-toolkit
sudo systemctl restart docker

# Verify GPU
docker run --rm --gpus all nvidia/cuda:12.2.0-base nvidia-smi
```

## Step 2: Clone and Configure

```bash
# Clone repository
cd /opt
sudo git clone https://github.com/yourrepo/ai-agent-platform.git
cd ai-agent-platform

# Create .env for production
sudo cp backend/.env.example backend/.env
sudo nano backend/.env

# Key settings to change:
# - SECRET_KEY: Generate with: python3 -c "import secrets; print(secrets.token_urlsafe(32))"
# - DATABASE_URL: Use strong password
# - LLM_PROVIDER: Set to "local"
# - BILLING_ENABLED: true for production
# - LOG_LEVEL: INFO for production
```

## Step 3: SSL/TLS Setup

### Option A: Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update nginx config
sudo nano docker/nginx.conf
# Update: ssl_certificate and ssl_certificate_key paths

# Create renewal hook
sudo mkdir -p /etc/letsencrypt/renewal-hooks/pre
sudo tee /etc/letsencrypt/renewal-hooks/pre/docker-compose.sh > /dev/null <<'EOF'
#!/bin/bash
cd /opt/ai-agent-platform
docker compose -f docker/docker-compose.gpu.yml exec -T nginx nginx -s reload
EOF
sudo chmod +x /etc/letsencrypt/renewal-hooks/pre/docker-compose.sh

# Setup renewal
sudo systemctl enable certbot.timer
```

### Option B: Self-Signed Certificates (Testing Only)

```bash
# Generate self-signed certificate
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes

# Copy to docker directory
mkdir -p docker/certs
cp cert.pem docker/certs/
cp key.pem docker/certs/
```

## Step 4: Database Setup

```bash
# Create dedicated postgres user
sudo -u postgres createuser -P ai_platform

# Create database
sudo -u postgres createdb -O ai_platform ai_agents

# Backup default password
sudo -u postgres psql -c "ALTER USER ai_platform WITH PASSWORD 'strong_password';"
```

## Step 5: Start Services

```bash
# Build images
sudo docker compose -f docker/docker-compose.gpu.yml build

# Start services
sudo docker compose -f docker/docker-compose.gpu.yml up -d

# Check status
sudo docker compose -f docker/docker-compose.gpu.yml ps

# Run migrations
sudo docker compose -f docker/docker-compose.gpu.yml exec api alembic upgrade head

# Check logs
sudo docker compose -f docker/docker-compose.gpu.yml logs -f api
```

## Step 6: Setup Monitoring

```bash
# Create monitoring script
sudo tee /usr/local/bin/check-platform.sh > /dev/null <<'EOF'
#!/bin/bash
echo "Checking AI Platform Health..."

# Check containers
docker compose -f /opt/ai-agent-platform/docker/docker-compose.gpu.yml ps

# Check GPU
nvidia-smi

# Check disk space
df -h /

# Check memory
free -h

# Check API
curl -s http://localhost:8000/health | jq .

# Check database
docker exec ai-platform-postgres pg_isready -U postgres

echo "Health check complete"
EOF
sudo chmod +x /usr/local/bin/check-platform.sh

# Add to crontab for hourly checks
(crontab -l 2>/dev/null; echo "0 * * * * /usr/local/bin/check-platform.sh >> /var/log/platform-health.log 2>&1") | crontab -
```

## Step 7: Backup Setup

```bash
# Create backup script
sudo tee /usr/local/bin/backup-platform.sh > /dev/null <<'EOF'
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Backup database
docker exec ai-platform-postgres pg_dump -U postgres ai_agents | gzip > $BACKUP_DIR/database_$DATE.sql.gz

# Backup LLM models
tar -czf $BACKUP_DIR/llm_models_$DATE.tar.gz /opt/ai-agent-platform/llm_models/ || true

# Backup configuration
tar -czf $BACKUP_DIR/config_$DATE.tar.gz /opt/ai-agent-platform/backend/.env

# Cleanup old backups (keep last 7 days)
find $BACKUP_DIR -type f -mtime +7 -delete

echo "Backup completed: $DATE"
EOF
sudo chmod +x /usr/local/bin/backup-platform.sh

# Daily backup at 2 AM
(crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/backup-platform.sh >> /var/log/platform-backup.log 2>&1") | crontab -
```

## Step 8: Firewall Configuration

```bash
# UFW firewall setup
sudo ufw enable

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP
sudo ufw allow 80/tcp

# Allow HTTPS
sudo ufw allow 443/tcp

# Block all else
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Verify
sudo ufw status
```

## Step 9: Create Admin User

```bash
# Create admin account
sudo docker compose -f docker/docker-compose.gpu.yml exec api python3 -c "
from app.models.tenant import Tenant
from app.models.user import User, UserRole
from app.core.auth import get_password_hash
from app.core.database import SessionLocal
import uuid

db = SessionLocal()

# Create tenant
tenant = Tenant(
    id=uuid.uuid4(),
    name='Admin Tenant',
    email='admin@example.com',
)
db.add(tenant)
db.flush()

# Create user
user = User(
    id=uuid.uuid4(),
    email='admin@example.com',
    hashed_password=get_password_hash('ChangeMe123!'),
    tenant_id=tenant.id,
    first_name='Admin',
    last_name='User',
    role=UserRole.OWNER,
    is_active=True,
    is_verified=True,
)
db.add(user)
db.commit()

print(f'Admin user created: admin@example.com')
print(f'Tenant ID: {tenant.id}')
"
```

## Ongoing Maintenance

### Weekly
```bash
# Check disk space
df -h

# Check GPU health
nvidia-smi

# Review logs
docker compose -f docker/docker-compose.gpu.yml logs --tail=100
```

### Monthly
```bash
# Update base images
docker pull postgres:16-alpine
docker pull redis:7-alpine
docker pull qdrant/qdrant:latest

# Rebuild application images
docker compose -f docker/docker-compose.gpu.yml build

# Restart services
docker compose -f docker/docker-compose.gpu.yml down
docker compose -f docker/docker-compose.gpu.yml up -d
```

### Security
```bash
# Rotate API keys regularly
# Review audit logs
docker exec ai-platform-postgres psql -U postgres -d ai_agents -c "SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT 20;"

# Check for failed logins
docker exec ai-platform-postgres psql -U postgres -d ai_agents -c "SELECT * FROM audit_logs WHERE success=false;"
```

## Troubleshooting

### Check Service Health
```bash
# All containers running?
docker ps -a

# API responding?
curl -v http://localhost:8000/health

# Database connected?
docker exec ai-platform-api python3 -c "from app.core.database import engine; engine.execute('SELECT 1')"

# Redis responding?
docker exec ai-platform-redis redis-cli ping

# GPU visible?
docker exec ai-platform-mistral nvidia-smi
```

### View Logs
```bash
# API errors
docker compose logs api | grep ERROR

# Worker errors
docker compose logs worker | grep ERROR

# All errors
docker compose logs | grep ERROR

# Real-time
docker compose logs -f api
```

### Database Issues
```bash
# Connect to DB
docker exec -it ai-platform-postgres psql -U postgres -d ai_agents

# Check tables
\dt

# Check data
SELECT * FROM tenants;
SELECT * FROM users;
```

### GPU Issues
```bash
# GPU memory usage
nvidia-smi dmon

# Check CUDA
docker exec ai-platform-mistral nvidia-smi

# GPU processes
nvidia-smi pmon
```

## Performance Tuning

### Database
```sql
-- Create indexes
CREATE INDEX idx_fast_queries ON agents(tenant_id, status);
CREATE INDEX idx_execution_queries ON executions(tenant_id, started_at);

-- Analyze query plans
EXPLAIN SELECT * FROM agents WHERE tenant_id = 'xxx';
```

### Redis
```bash
# Monitor Redis
redis-cli monitor

# Check memory
redis-cli INFO memory

# Increase eviction policy
redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

### GPU Memory
```python
# In config
GPU_MEMORY_FRACTION=0.8  # Adjust if getting OOM
LLM_BATCH_SIZE=1  # Reduce batch size
LLM_MAX_TOKENS=1024  # Reduce max tokens
```

## Disaster Recovery

### Database Recovery
```bash
# From backup
gunzip < /backups/database_YYYYMMDD_HHMMSS.sql.gz | \
docker exec -i ai-platform-postgres psql -U postgres
```

### Full System Restore
```bash
# Stop services
docker compose -f docker/docker-compose.gpu.yml down

# Restore configuration
tar -xzf /backups/config_YYYYMMDD_HHMMSS.tar.gz -C /opt/ai-agent-platform/

# Restore database
gunzip < /backups/database_YYYYMMDD_HHMMSS.sql.gz | \
docker exec -i ai-platform-postgres psql -U postgres

# Start services
docker compose -f docker/docker-compose.gpu.yml up -d

# Verify
curl http://localhost:8000/health
```

---

**Production deployment complete!** Your AI Agent Platform is now running in production.

Monitor regularly and keep backups current!
