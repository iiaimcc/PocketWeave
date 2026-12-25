# Starting PocketWeave Web Application

Build the local web application images from this repository.

## Quick Start

```bash
cd web
docker compose up --build -d
```

## Images

Docker Compose builds the following application images locally:
- `pocketweave-webapp-api:local` - API service
- `pocketweave-webapp-worker:local` - Worker service
- `pocketweave-webapp-frontend-react:local` - Frontend service  
- `redis:7-alpine` - Redis service

## Environment Variables

Most variables don't need to be changed. See `.env.example` for all options.

**Variables you might want to customize:**

- `FRONTEND_PORT` - Port for frontend (default: 5900)
- `CUDA_VISIBLE_DEVICES` - GPU device IDs (default: 0)
- `WORKER_TIMEOUT` - Maximum job execution time in seconds (default: 600 = 10 minutes)
- `JOB_TTL_HOURS` - How long to keep job data before cleanup (default: 48 hours)

## Accessing the Webapp

Once started, access the webapp at:
- Frontend: http://localhost:5900 (or the port specified by FRONTEND_PORT)

## Stopping the Services

```bash
docker compose down
```



