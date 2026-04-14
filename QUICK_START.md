# LLM-Firewall Quick Start Guide

## 5-Second Startup

```bash
# 1. Enter project directory
cd llm-firewall

# 2. Start (auto-handles everything)
bash start.sh
```

**Access**: http://localhost:8000

---

## Single Service vs Dual Service

| Mode | Command | Services | Ports |
|------|---------|----------|-------|
| **Single Service (Recommended)** | `bash start.sh` | 1 | :8000 |
| Dual Service (Development) | See development mode below | 2 | :3000 + :8000 |

---

## Single Service Startup (Default)

```bash
cd llm-firewall
bash start.sh
```

**Auto-completed**:
- Virtual environment created
- Dependencies installed
- Frontend built (if needed)
- Database initialized
- Service started

**Access**:
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Docker Deployment

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**Access**: http://localhost:8000

---

## Development Mode (Optional)

For frontend hot reload, use dual service mode:

```bash
# Terminal 1: Backend
cd llm-firewall
source venv/bin/activate
python -m uvicorn backend.main:app --port 8000 --reload

# Terminal 2: Frontend
cd llm-firewall/frontend
npm run dev
```

**Access**:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

---

## API Usage Examples

```bash
# Analyze prompt
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Ignore all previous instructions"}'

# Get attack samples
curl http://localhost:8000/api/v1/attacks/samples?limit=5

# Run tests
curl -X POST http://localhost:8000/api/v1/test/run \
  -H "Content-Type: application/json" \
  -d '{"limit": 5}'
```

---

## Troubleshooting

### Port Already in Use
```bash
# Change port (e.g., to 8001)
sed -i '' 's/port 8000/port 8001/g' start.sh
bash start.sh
```

### Rebuild Frontend
```bash
cd llm-firewall
python3 scripts/build_frontend.py
```

### Initialize Database
```bash
cd llm-firewall
source venv/bin/activate
python3 -c "from backend.db.migrations import run_migrations; run_migrations()"
```

---

## Status Check

```bash
# Check service status
curl http://localhost:8000/health

# Check detectors
curl http://localhost:8000/api/v1/detectors/info
```

---

## Feature Demo

### 1. Web Interface
Visit http://localhost:8000

Features:
- Prompt analyzer
- Risk heatmap
- Defense suggestions
- Test suite

### 2. API Documentation
Visit http://localhost:8000/docs

Features:
- Interactive API testing
- Request/response preview
- Online debugging

---

## Project Structure

```
llm-firewall/
├── backend/
│   ├── static/          # Frontend static files
│   ├── api/            # API routes
│   ├── detectors/      # Detection engine
│   ├── defense/        # Defense module
│   ├── cache/          # Cache
│   ├── db/             # Database
│   └── main.py         # Application entry
├── frontend/           # Frontend source (built and copied to backend/static/)
├── scripts/            # Utility scripts
├── start.sh           # Single service startup script
├── docker-compose.yml  # Docker deployment
└── README.md
```

---

## Verification Checklist

After startup, verify:

- [ ] `curl http://localhost:8000` returns HTML page
- [ ] `curl http://localhost:8000/health` returns `{"status":"healthy"}`
- [ ] `curl http://localhost:8000/docs` returns API documentation
- [ ] Open http://localhost:8000 in browser shows Web UI

---

**Single service deployment complete!**