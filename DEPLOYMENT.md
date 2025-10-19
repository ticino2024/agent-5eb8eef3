# Deployment Guide

This guide provides detailed instructions for deploying the Blog Platform AI Agent application.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Database Migration](#database-migration)
6. [Monitoring and Maintenance](#monitoring-and-maintenance)

## Prerequisites

### System Requirements

- **Operating System**: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- **Memory**: Minimum 4GB RAM, recommended 8GB+
- **Storage**: 20GB free disk space
- **Python**: Version 3.9 or higher
- **PostgreSQL**: Version 15 or higher

### Required Services

- PostgreSQL database
- Redis (optional, for caching)
- Reverse proxy (nginx or Caddy)
- SSL certificate (Let's Encrypt recommended)

### API Keys

- OpenAI API key (for GPT-4) OR
- Anthropic API key (for Claude)

## Local Development

### 1. Setup Virtual Environment

```bash
# Create virtual environment
python3.9 -m venv venv

# Activate on Linux/Mac
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Application
DEBUG=True
ENVIRONMENT=development

# API Keys
OPENAI_API_KEY=sk-...your-key...

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/blogdb

# Security
SECRET_KEY=your-secret-key-here

# Server
HOST=0.0.0.0
PORT=8000
```

### 4. Setup Database

```bash
# Create database
createdb blogdb

# Run migrations
alembic upgrade head
```

### 5. Start Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Visit http://localhost:8000/docs for API documentation.

## Docker Deployment

### Development with Docker

```bash
# Build and start services
docker-compose up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### Production Docker Setup

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: blog_postgres_prod
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: ${DB_NAME}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
    networks:
      - blog_network

  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: blog_app_prod
    environment:
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/${DB_NAME}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - SECRET_KEY=${SECRET_KEY}
      - DEBUG=False
      - ENVIRONMENT=production
    volumes:
      - ./logs:/app/logs
      - ./chroma_db:/app/chroma_db
    depends_on:
      - postgres
    restart: unless-stopped
    networks:
      - blog_network

  nginx:
    image: nginx:alpine
    container_name: blog_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - app
    restart: unless-stopped
    networks:
      - blog_network

volumes:
  postgres_data:

networks:
  blog_network:
    driver: bridge
```

Deploy:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Production Deployment

### 1. Server Setup (Ubuntu 20.04+)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3.9 python3.9-venv python3-pip postgresql nginx certbot python3-certbot-nginx

# Create application user
sudo useradd -m -s /bin/bash blogapp
sudo su - blogapp
```

### 2. Application Setup

```bash
# Clone repository
git clone <repository-url> /home/blogapp/app
cd /home/blogapp/app

# Setup virtual environment
python3.9 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn
```

### 3. Database Setup

```bash
# Create PostgreSQL user and database
sudo -u postgres psql

CREATE DATABASE blogdb;
CREATE USER bloguser WITH PASSWORD 'strong_password';
GRANT ALL PRIVILEGES ON DATABASE blogdb TO bloguser;
\q

# Run migrations
cd /home/blogapp/app
source venv/bin/activate
alembic upgrade head
```

### 4. Configure Systemd Service

Create `/etc/systemd/system/blogapp.service`:

```ini
[Unit]
Description=Blog Platform AI Agent
After=network.target postgresql.service

[Service]
User=blogapp
Group=blogapp
WorkingDirectory=/home/blogapp/app
Environment="PATH=/home/blogapp/app/venv/bin"
EnvironmentFile=/home/blogapp/app/.env
ExecStart=/home/blogapp/app/venv/bin/gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --access-logfile /home/blogapp/app/logs/access.log \
    --error-logfile /home/blogapp/app/logs/error.log

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable blogapp
sudo systemctl start blogapp
sudo systemctl status blogapp
```

### 5. Configure Nginx

Create `/etc/nginx/sites-available/blogapp`:

```nginx
upstream blogapp {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    location / {
        return 301 https://$server_name$request_uri;
    }

    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    client_max_body_size 10M;

    location / {
        proxy_pass http://blogapp;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }

    location /api/agent/stream {
        proxy_pass http://blogapp;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 300s;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/blogapp /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 6. SSL Certificate

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### 7. Firewall Configuration

```bash
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

## Database Migration

### Creating a Migration

```bash
# Auto-generate migration
alembic revision --autogenerate -m "description of changes"

# Manual migration
alembic revision -m "description"
```

### Applying Migrations

```bash
# Upgrade to latest
alembic upgrade head

# Upgrade one version
alembic upgrade +1

# Downgrade one version
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

### Backup Before Migration

```bash
# Backup database
pg_dump -U bloguser -h localhost blogdb > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore database
psql -U bloguser -h localhost blogdb < backup_20240101_120000.sql
```

## Monitoring and Maintenance

### Application Logs

```bash
# View application logs
sudo journalctl -u blogapp -f

# View nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# View application logs
tail -f /home/blogapp/app/logs/app.log
```

### Health Checks

```bash
# Check service status
sudo systemctl status blogapp

# Check database connection
psql -U bloguser -h localhost -d blogdb -c "SELECT version();"

# Check API health
curl http://localhost:8000/health
```

### Performance Monitoring

Install monitoring tools:

```bash
# Install Prometheus exporter (optional)
pip install prometheus-fastapi-instrumentator
```

### Backup Strategy

Create backup script `/home/blogapp/backup.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/home/blogapp/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump -U bloguser blogdb | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Vector database backup
tar -czf $BACKUP_DIR/chroma_$DATE.tar.gz /home/blogapp/app/chroma_db

# Keep only last 7 days
find $BACKUP_DIR -name "*.gz" -mtime +7 -delete
```

Add to crontab:

```bash
# Daily backup at 2 AM
0 2 * * * /home/blogapp/backup.sh
```

### Scaling Considerations

For high-traffic deployments:

1. **Horizontal Scaling**: Use multiple app instances behind a load balancer
2. **Database**: Use connection pooling and read replicas
3. **Caching**: Add Redis for caching frequently accessed data
4. **CDN**: Use CDN for static assets
5. **Vector DB**: Consider managed Pinecone or Weaviate for production

### Updates and Maintenance

```bash
# Pull latest code
cd /home/blogapp/app
git pull origin main

# Update dependencies
source venv/bin/activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Restart service
sudo systemctl restart blogapp
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check DATABASE_URL in .env
   - Verify PostgreSQL is running
   - Check firewall rules

2. **API Key Issues**
   - Verify OPENAI_API_KEY or ANTHROPIC_API_KEY
   - Check API key permissions and quotas

3. **Vector Store Issues**
   - Check chroma_db directory permissions
   - Verify sufficient disk space

4. **High Memory Usage**
   - Reduce number of workers
   - Implement request rate limiting
   - Add caching layer

For more help, check the logs and open an issue on GitHub.
