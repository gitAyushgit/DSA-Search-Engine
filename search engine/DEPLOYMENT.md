# DSA Search Engine - Deployment Guide

This guide covers deploying the DSA Search Engine to various platforms and environments.

## Local Development Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- Git

### Quick Start
```bash
# Clone the repository
git clone <repository-url>
cd dsa-search-engine

# Run setup script
python setup.py

# Start the application
python run.py
```

### Manual Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Initialize with sample data
python run.py init

# Start the application
python run.py
```

## Production Deployment

### Using Gunicorn (Recommended)

1. **Install Gunicorn**
```bash
pip install gunicorn
```

2. **Create Gunicorn configuration**
Create `gunicorn.conf.py`:
```python
bind = "0.0.0.0:8000"
workers = 4
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
preload_app = True
```

3. **Start with Gunicorn**
```bash
gunicorn -c gunicorn.conf.py run:app
```

### Using Docker

1. **Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium

# Copy application code
COPY . .

# Create data directory
RUN mkdir -p data

# Expose port
EXPOSE 8000

# Start command
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "run:app"]
```

2. **Build and run**
```bash
docker build -t dsa-search-engine .
docker run -p 8000:8000 dsa-search-engine
```

### Using Docker Compose

1. **Create docker-compose.yml**
```yaml
version: '3.8'

services:
  dsa-search-engine:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/app/data
    environment:
      - DEBUG=False
      - SECRET_KEY=your-production-secret-key
    restart: unless-stopped
```

2. **Run with Docker Compose**
```bash
docker-compose up -d
```

## Cloud Deployment

### Heroku

1. **Create Procfile**
```
web: gunicorn run:app
```

2. **Create runtime.txt**
```
python-3.9.18
```

3. **Deploy**
```bash
heroku create your-app-name
git push heroku main
```

### AWS EC2

1. **Launch EC2 instance**
2. **Install dependencies**
```bash
sudo apt-get update
sudo apt-get install python3-pip python3-venv nginx
```

3. **Setup application**
```bash
git clone <repository-url>
cd dsa-search-engine
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Setup systemd service**
Create `/etc/systemd/system/dsa-search-engine.service`:
```ini
[Unit]
Description=DSA Search Engine
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/dsa-search-engine
Environment=PATH=/home/ubuntu/dsa-search-engine/venv/bin
ExecStart=/home/ubuntu/dsa-search-engine/venv/bin/gunicorn -c gunicorn.conf.py run:app
Restart=always

[Install]
WantedBy=multi-user.target
```

5. **Start service**
```bash
sudo systemctl enable dsa-search-engine
sudo systemctl start dsa-search-engine
```

### Google Cloud Platform

1. **Create app.yaml**
```yaml
runtime: python39
entrypoint: gunicorn -b :$PORT run:app

instance_class: F1

automatic_scaling:
  target_cpu_utilization: 0.6
  min_instances: 1
  max_instances: 10

env_variables:
  DEBUG: "False"
```

2. **Deploy**
```bash
gcloud app deploy
```

## Environment Configuration

### Production Environment Variables

Create `.env` file:
```env
SECRET_KEY=your-super-secret-production-key
DEBUG=False
DATABASE_PATH=data/problems.json
MAX_RESULTS=20
MIN_SCORE_THRESHOLD=0.1
CACHE_TIMEOUT=3600
SEARCH_TIMEOUT=0.5
```

### Security Considerations

1. **Change default secret key**
2. **Use HTTPS in production**
3. **Set up proper logging**
4. **Configure rate limiting**
5. **Use environment variables for sensitive data**

## Performance Optimization

### Database Optimization

1. **Use Redis for caching**
```python
import redis
redis_client = redis.Redis(host='localhost', port=6379, db=0)
```

2. **Implement database indexing**
3. **Use connection pooling**

### Search Engine Optimization

1. **Pre-build search index**
2. **Use background workers for indexing**
3. **Implement result caching**

### Web Server Optimization

1. **Use CDN for static files**
2. **Enable gzip compression**
3. **Set proper cache headers**

## Monitoring and Logging

### Application Logging

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
```

### Health Checks

Create `/health` endpoint:
```python
@app.route('/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'database': len(database.get_all_problems()),
        'search_engine': 'ready'
    })
```

## Backup and Recovery

### Database Backup

```bash
# Backup problems.json
cp data/problems.json data/problems.json.backup

# Automated backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
cp data/problems.json data/backup/problems_$DATE.json
```

### Recovery

```bash
# Restore from backup
cp data/backup/problems_20240101_120000.json data/problems.json
```

## Troubleshooting

### Common Issues

1. **Port already in use**
```bash
lsof -i :5000
kill -9 <PID>
```

2. **Memory issues**
- Reduce number of workers
- Increase server memory
- Optimize search index

3. **Database corruption**
- Restore from backup
- Rebuild search index

### Debug Mode

```bash
export DEBUG=True
python run.py
```

## Scaling Considerations

### Horizontal Scaling

1. **Load balancer setup**
2. **Database replication**
3. **Session management**

### Vertical Scaling

1. **Increase server resources**
2. **Optimize application code**
3. **Use faster storage**

## Maintenance

### Regular Tasks

1. **Update dependencies**
```bash
pip install --upgrade -r requirements.txt
```

2. **Backup database**
3. **Monitor performance**
4. **Update search index**

### Updates

1. **Pull latest code**
2. **Run migrations**
3. **Restart services**
4. **Verify functionality**
