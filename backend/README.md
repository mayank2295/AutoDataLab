# Production-Grade AutoDataLab Backend

This is the FastAPI backend for AutoDataLab with Celery workers, PostgreSQL, Redis, and MinIO (S3-compatible storage).

## Architecture

- **Backend**: FastAPI (Python)
- **Worker**: Celery for background jobs
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Storage**: MinIO (S3-compatible, for local dev)

## Local Development Setup

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (optional, for local development without Docker)

### Quick Start

1. **Build and start all services:**

   ```bash
   docker-compose build
   docker-compose up
   ```

2. **Services will be available at:**
   - Backend API: http://localhost:8000
   - API Docs (Swagger): http://localhost:8000/docs
   - MinIO Console: http://localhost:9001 (credentials: minioadmin/minioadmin)
   - PostgreSQL: localhost:5432
   - Redis: localhost:6379

3. **Test the API:**
   - Open http://localhost:8000/docs
   - Try the POST /api/v1/upload endpoint
   - Check job status with GET /api/v1/jobs/{job_id}/status

### Environment Variables

Copy `.env.example` to `.env` and adjust as needed. Default values work for local Docker setup.

## API Endpoints

- `POST /api/v1/upload` - Upload a CSV file and create a processing job
- `GET /api/v1/jobs/{job_id}/status` - Get job status and results

## Development Workflow

1. Make changes to code in `backend/` directory
2. Changes auto-reload (volume mounted in docker-compose.yml)
3. Check worker logs: `docker-compose logs -f worker`
4. Check backend logs: `docker-compose logs -f backend`

## Production Deployment

See the main project README for production deployment instructions including:

- AWS S3 for artifact storage
- RDS for PostgreSQL
- ElastiCache for Redis
- ECS/Fargate for containers
- Auth0/Cognito for authentication

## Stopping Services

```bash
docker-compose down
```

To remove volumes (database data):

```bash
docker-compose down -v
```
