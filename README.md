# VillageTwin AI Digital Twin

An AI-powered digital twin system that models rural village dynamics across water, crops, energy, and income systems. Enables stakeholders to simulate what-if scenarios and make data-driven decisions for sustainable rural development.

## Features

- **Multi-System Modeling**: Water usage, crop yields, energy consumption, and income patterns
- **Scenario Simulation**: Test rainfall changes, infrastructure upgrades, crop patterns, and policy interventions
- **AI Explainability**: SHAP/LIME-powered explanations for all predictions
- **Cascading Impact Analysis**: Track how changes in one system affect others
- **Privacy-First**: Uses only synthetic and public datasets
- **Interactive Dashboard**: Real-time visualizations and risk heatmaps

## Architecture

```
Frontend (React + TypeScript)
    ↕
Backend API (FastAPI)
    ↕
Simulation Engine
    ↕
AI Models (Water, Crop, Energy, Income)
    ↕
Data Layer (SQLite/PostgreSQL)
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (optional)

### Local Development

1. **Backend Setup**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
uvicorn app.main:app --reload
```

2. **Frontend Setup**
```bash
cd frontend
npm install
npm run dev
```

3. **Access the Application**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Docker Deployment

```bash
docker-compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── db/           # Database models & migrations
│   │   ├── models/       # Pydantic models
│   │   └── services/     # Business logic
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── services/     # API clients
│   │   └── types/        # TypeScript types
│   └── package.json
├── models/
│   ├── water/           # Water usage model
│   ├── crop/            # Crop yield model
│   ├── energy/          # Energy consumption model
│   ├── income/          # Income & livelihood model
│   └── explainability/  # SHAP/LIME integration
├── tests/
│   ├── unit/            # Unit tests
│   ├── property/        # Property-based tests
│   └── integration/     # Integration tests
└── data/                # Sample datasets

```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/
pytest tests/property/ --hypothesis-show-statistics
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Documentation

- [Design Document](design.md) - System architecture and design decisions
- [Requirements](requirements.md) - Functional and non-functional requirements
- [Implementation Tasks](tasks.md) - Development roadmap
- [API Documentation](http://localhost:8000/docs) - Interactive API docs (when running)

## Technology Stack

### Backend
- FastAPI - Web framework
- SQLAlchemy - ORM
- Scikit-learn, Prophet - ML models
- SHAP, LIME - Explainability
- Celery - Task queue
- Hypothesis - Property-based testing

### Frontend
- React 18 - UI framework
- TypeScript - Type safety
- Tailwind CSS - Styling
- Recharts - Data visualization
- fast-check - Property-based testing

### Infrastructure
- Docker - Containerization
- PostgreSQL - Production database
- Redis - Task queue backend
- Nginx - Frontend serving

## Contributing

This project follows a property-based testing approach. All new features must include:
1. Unit tests for specific examples
2. Property tests validating universal correctness properties
3. Integration tests for end-to-end flows

See [tasks.md](tasks.md) for the implementation roadmap.

## License

MIT License - See LICENSE file for details

## Privacy & Ethics

- Uses only synthetic and public datasets
- No personally identifiable information (PII)
- All predictions labeled as decision-support, not prescriptive
- Transparent AI with explainability features

## Support

For questions or issues, please open a GitHub issue or contact the development team.
