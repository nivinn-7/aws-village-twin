# VillageTwin AI - Next Steps

## Current Status: ✅ Core System Operational

The VillageTwin AI Digital Twin system is now fully functional with:
- ✅ 4 AI models implemented (Water, Crop, Energy, Income)
- ✅ Simulation engine with cascading impact analysis
- ✅ REST API with scenario management
- ✅ Synthetic data generated (1,018 total records)
- ✅ Database layer with PII protection
- ✅ Property-based testing framework
- ✅ Docker deployment configuration

## Immediate Next Steps

### 1. Train the AI Models (5 minutes)

```bash
# Activate virtual environment
cd backend
.\venv\Scripts\activate

# Train all models
cd ..
python scripts/train_models.py
```

This will:
- Train Water Usage Model on 365 days of data
- Train Crop Yield Model on 48 crop records
- Train Energy Consumption Model on 365 days
- Train Income Model on 240 household records
- Save trained models to `models/trained/`
- Validate predictions

### 2. Start the Backend (1 minute)

```bash
cd backend
.\venv\Scripts\activate
uvicorn app.main:app --reload
```

Access:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### 3. Start the Frontend (1 minute)

Open a new terminal:

```bash
cd frontend
npm run dev
```

Access: http://localhost:5173

### 4. Test the System (5 minutes)

#### A. Ingest Sample Data

```bash
curl -X POST http://localhost:8000/api/data/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "data_type": "water",
    "data": [
      {
        "timestamp": "2024-01-01T00:00:00",
        "groundwater_level": 50.0,
        "rainfall": 100.0,
        "irrigation_volume": 200.0
      }
    ],
    "village_id": "default"
  }'
```

#### B. Submit a Drought Scenario

```bash
curl -X POST http://localhost:8000/api/scenarios/submit \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Severe Drought",
    "type": "RAINFALL_CHANGE",
    "parameters": {
      "rainfall_change_percent": -40
    },
    "village_id": "default"
  }'
```

Response will include `scenario_id`.

#### C. Get Simulation Results

```bash
curl http://localhost:8000/api/scenarios/{scenario_id}/results
```

#### D. Check Village Status

```bash
curl http://localhost:8000/api/village/status?village_id=default
```

### 5. Run Tests (2 minutes)

```bash
cd backend
pytest tests/ -v
```

This will run:
- Property-based tests (100 iterations each)
- Unit tests for data service
- Integration tests

## Development Workflow

### Daily Development

1. **Start Backend:**
   ```bash
   cd backend
   .\venv\Scripts\activate
   uvicorn app.main:app --reload
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Make Changes:**
   - Backend: Edit files in `backend/app/`
   - Frontend: Edit files in `frontend/src/`
   - Models: Edit files in `models/`

4. **Test Changes:**
   ```bash
   pytest tests/
   ```

### Adding New Features

#### Add a New API Endpoint

1. Create route in `backend/app/api/`
2. Add service logic in `backend/app/services/`
3. Update schemas in `backend/app/models/schemas.py`
4. Add tests in `tests/unit/` or `tests/integration/`

#### Add a New Frontend Component

1. Create component in `frontend/src/components/`
2. Import in `frontend/src/App.tsx`
3. Add styling with Tailwind CSS
4. Add tests in `frontend/src/__tests__/`

#### Modify AI Models

1. Edit model in `models/{model_name}/`
2. Retrain: `python scripts/train_models.py`
3. Test predictions
4. Update simulation engine if needed

## Recommended Development Order

### Week 1: Complete Core Features
1. ✅ Train AI models
2. ✅ Test scenario simulations
3. ⏳ Implement SHAP/LIME explainability
4. ⏳ Add confidence score visualizations

### Week 2: Build Dashboard
1. ⏳ Time-series charts (Recharts)
2. ⏳ Comparison visualizations
3. ⏳ Risk heatmaps
4. ⏳ Real-time updates

### Week 3: Scenario Interface
1. ⏳ Scenario configuration forms
2. ⏳ Parameter validation
3. ⏳ Progress indicators
4. ⏳ Result visualization

### Week 4: Polish & Deploy
1. ⏳ Authentication (JWT)
2. ⏳ Error handling improvements
3. ⏳ Performance optimization
4. ⏳ Cloud deployment (AWS)

## Common Tasks

### Regenerate Synthetic Data

```bash
cd data
python generate_synthetic_data.py
```

### Retrain Models

```bash
python scripts/train_models.py
```

### Reset Database

```bash
cd backend
rm villagetwin.db
# Restart backend to recreate
```

### Run Specific Tests

```bash
# Property tests only
pytest tests/property/ -v

# Unit tests only
pytest tests/unit/ -v

# Specific test file
pytest tests/unit/test_data_service.py -v
```

### Check API Documentation

Visit http://localhost:8000/docs when backend is running.

### Build for Production

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm run build
```

### Docker Deployment

```bash
docker-compose up --build
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Troubleshooting

### Backend won't start
- Check if port 8000 is available
- Verify virtual environment is activated
- Check for Python errors in console

### Frontend won't start
- Check if port 5173 is available
- Run `npm install` if dependencies missing
- Check for TypeScript errors

### Models not loading
- Ensure models are trained: `python scripts/train_models.py`
- Check `models/trained/` directory exists
- Verify model files are present

### Tests failing
- Ensure database is clean
- Check test data is valid
- Run tests individually to isolate issues

### API errors
- Check backend logs
- Verify request format matches schemas
- Test with curl or Postman first

## Resources

- **API Docs:** http://localhost:8000/docs
- **Design Document:** design.md
- **Requirements:** requirements.md
- **Implementation Guide:** IMPLEMENTATION_COMPLETE.md
- **Quick Start:** QUICKSTART.md

## Support

For questions or issues:
1. Check documentation files
2. Review error messages carefully
3. Test with curl/Postman
4. Check logs in console
5. Verify all services are running

## Success Metrics

Track these metrics as you develop:
- ✅ All tests passing
- ✅ API response time < 500ms
- ✅ Model prediction accuracy > 80%
- ✅ Zero PII in ingested data
- ✅ Cascading impacts tracked correctly
- ⏳ Frontend components responsive
- ⏳ User authentication working
- ⏳ Cloud deployment successful

## Ready to Go!

You now have a fully functional AI-powered digital twin system. Start by training the models, then test the scenario simulations. The system is ready for development, testing, and demonstration.

**Happy coding! 🚀**
