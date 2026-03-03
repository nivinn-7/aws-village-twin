# VillageTwin AI - Quick Start Guide

## Project Setup Complete! ✅

The VillageTwin AI Digital Twin project has been successfully initialized with:

- ✅ Backend (FastAPI + Python) with database models and API endpoints
- ✅ Frontend (React + TypeScript + Tailwind CSS)
- ✅ Docker configuration for containerized deployment
- ✅ Property-based testing framework (Hypothesis + fast-check)
- ✅ Database layer with SQLite/PostgreSQL support
- ✅ Initial API routes for data ingestion, scenarios, and village status

## Next Steps

### 1. Start the Backend (Development Mode)

```bash
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

The backend API will be available at:
- API: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

### 2. Start the Frontend (Development Mode)

Open a new terminal:

```bash
cd frontend
npm run dev
```

The frontend will be available at: http://localhost:5173

### 3. Test the API

Once the backend is running, you can test it:

```bash
# Health check
curl http://localhost:8000/health

# Get village status
curl http://localhost:8000/api/village/status
```

### 4. Run Tests

```bash
cd backend
pytest tests/
```

## Docker Deployment (Alternative)

To run everything with Docker:

```bash
docker-compose up --build
```

This will start:
- Backend API on port 8000
- Frontend on port 3000
- PostgreSQL database on port 5432
- Redis on port 6379
- Celery worker for background tasks

## Project Structure

```
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── db/          # Database models
│   │   ├── models/      # Pydantic schemas
│   │   └── services/    # Business logic
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── App.tsx     # Main app component
│   │   └── main.tsx    # Entry point
│   └── package.json
├── models/              # AI/ML models (to be implemented)
├── tests/               # Test suites
└── docker-compose.yml   # Docker configuration
```

## Implementation Roadmap

According to `tasks.md`, the next tasks are:

1. ✅ Task 1: Project structure and environment setup (COMPLETED)
2. ⏭️ Task 2: Implement data layer foundation
   - Database schema (done)
   - Data ingestion service (done)
   - Property tests for data layer
3. ⏭️ Task 4: Implement Water Usage Model
4. ⏭️ Task 5: Implement Crop Yield Model
5. ⏭️ Task 6: Implement Energy Consumption Model
6. ⏭️ Task 7: Implement Income and Livelihood Model
7. ⏭️ Task 9: Implement Explainability Module
8. ⏭️ Task 10: Implement Simulation Engine

## Available Commands

### Backend
```bash
# Activate virtual environment
.\venv\Scripts\activate

# Run development server
uvicorn app.main:app --reload

# Run tests
pytest tests/

# Run property tests with statistics
pytest tests/property/ --hypothesis-show-statistics
```

### Frontend
```bash
# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test
```

## Configuration

### Backend (.env)
The backend configuration is in `backend/.env`. Key settings:
- `DATABASE_URL`: Database connection string
- `CORS_ORIGINS`: Allowed frontend origins
- `SECRET_KEY`: JWT secret (change in production!)

### Frontend
The frontend proxies API requests to the backend automatically via Vite configuration.

## Documentation

- [Design Document](design.md) - System architecture and design
- [Requirements](requirements.md) - Functional requirements
- [Tasks](tasks.md) - Implementation roadmap
- [API Docs](http://localhost:8000/docs) - Interactive API documentation (when running)

## Troubleshooting

### Backend won't start
- Ensure virtual environment is activated
- Check if port 8000 is available
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Frontend won't start
- Ensure Node.js is installed (v20+)
- Check if port 5173 is available
- Verify dependencies: `npm install`

### Database errors
- The default SQLite database will be created automatically
- For PostgreSQL, ensure the database exists and connection string is correct

## Support

For questions or issues, refer to the design and requirements documents, or check the implementation tasks in `tasks.md`.
