# Design Document: VillageTwin AI Digital Twin

## Overview

VillageTwin AI is a multi-layered system that creates a digital twin of a rural village by modeling the interconnected dynamics of water, crops, energy, and income. The architecture follows a clear separation of concerns with a React frontend, FastAPI backend, AI/ML layer with four specialized models, a scenario-based simulation engine, and a data layer supporting both SQLite and PostgreSQL.

The system enables stakeholders to explore what-if scenarios by injecting changes (e.g., reduced rainfall, solar pumps, crop pattern shifts) and observing cascading impacts across all village systems. Each AI model provides predictions with confidence scores and explainability features using SHAP/LIME to ensure transparency for non-technical users.

Key design principles:
- **Modularity**: Each AI model operates independently but shares outputs through the simulation engine
- **Explainability**: All predictions include confidence scores and feature importance
- **Privacy-first**: Only synthetic and public data, with validation to reject PII
- **Scalability**: Containerized deployment supporting multiple village instances
- **Cascading simulation**: Changes propagate through systems in dependency order (water → crops → energy → income)

## Architecture

The system follows a layered architecture:

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend Layer                        │
│              (React + Tailwind CSS)                      │
│  - Dashboard  - Scenario Interface  - Visualizations    │
└─────────────────────────────────────────────────────────┘
                          ↕ REST API
┌─────────────────────────────────────────────────────────┐
│                    Backend Layer                         │
│                   (FastAPI + Python)                     │
│  - API Endpoints  - Request Validation  - Orchestration │
└─────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────┐
│                 Simulation Engine                        │
│  - Scenario Injection  - Model Orchestration            │
│  - Cascading Impact Tracking  - Result Aggregation      │
└─────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────┐
│                    AI/ML Layer                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │  Water   │ │  Crop    │ │  Energy  │ │  Income  │  │
│  │  Model   │ │  Model   │ │  Model   │ │  Model   │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
│                                                          │
│              Explainability Module (SHAP/LIME)          │
└─────────────────────────────────────────────────────────┘
                          ↕
┌─────────────────────────────────────────────────────────┐
│                    Data Layer                            │
│  - SQLite/PostgreSQL  - Pandas/NumPy Processing         │
│  - CSV/JSON Ingestion  - Data Validation                │
└─────────────────────────────────────────────────────────┘
```

**Data Flow:**
1. User configures scenario via Frontend
2. Backend validates and forwards to Simulation Engine
3. Simulation Engine injects scenario parameters into baseline data
4. AI Models execute in dependency order: Water → Crops → Energy → Income
5. Each model outputs predictions + confidence scores
6. Explainability Module computes feature importance
7. Simulation Engine aggregates results and computes before/after comparisons
8. Backend returns results to Frontend
9. Frontend renders visualizations with explanations

## Components and Interfaces

### Frontend Components

**Dashboard Component**
- Displays village overview with current status across all systems
- Renders time-series charts for historical trends
- Shows risk heatmaps highlighting areas of concern
- Integrates with Backend via REST API

**Scenario Interface Component**
- Provides form-based scenario configuration
- Supports four scenario types: rainfall change, infrastructure change, crop pattern change, policy intervention
- Validates user inputs before submission
- Displays progress indicators during simulation

**Visualization Component**
- Renders before-vs-after comparison charts using Recharts
- Displays confidence scores and explanations alongside predictions
- Supports interactive exploration of results
- Generates risk heatmaps using color gradients

### Backend Components

**API Router**
- Exposes REST endpoints: `/data/ingest`, `/scenarios/submit`, `/scenarios/{id}/results`, `/village/status`
- Handles authentication and CORS
- Validates request payloads against schemas
- Returns standardized JSON responses

**Orchestration Service**
- Coordinates between Simulation Engine and AI Models
- Manages scenario execution lifecycle
- Handles error propagation and rollback
- Provides progress tracking for long-running simulations

### Simulation Engine

**Scenario Injector**
- Accepts scenario parameters (type, magnitude, duration)
- Modifies baseline data according to scenario rules
- Example: Rainfall decrease of 20% reduces water availability by applying multiplier to historical data

**Model Orchestrator**
- Executes AI Models in dependency order
- Passes outputs from upstream models to downstream models
- Example: Water Model output (groundwater level) → Crop Model input (water availability)

**Impact Aggregator**
- Collects predictions from all models
- Computes before-and-after deltas for each metric
- Generates unified impact report with cascading effects highlighted

### AI/ML Models

**WaterUsageModel**
- **Input**: Historical water usage, rainfall data, irrigation patterns, scenario parameters
- **Algorithm**: Time-series forecasting using Prophet for trend/seasonality, Scikit-learn for regression
- **Output**: Groundwater level forecast, Water_Stress_Index (0-1 scale), confidence scores
- **Training**: Trained on synthetic village water data with seasonal patterns

**CropYieldModel**
- **Input**: Crop type, soil conditions, water availability (from WaterUsageModel), temperature, scenario parameters
- **Algorithm**: Random Forest Regression (Scikit-learn) for yield prediction
- **Output**: Expected yield (kg/hectare), crop failure risk (probability), confidence intervals
- **Training**: Trained on public agricultural datasets with crop-water-soil relationships

**EnergyConsumptionModel**
- **Input**: Irrigation activity, household count, water pumping needs (from WaterUsageModel), scenario parameters
- **Algorithm**: Linear Regression with feature engineering for energy demand patterns
- **Output**: Energy demand (kWh), energy cost (currency), confidence scores
- **Training**: Trained on public energy consumption data correlated with agricultural activity

**IncomeLivelihoodModel**
- **Input**: Crop yields (from CropYieldModel), energy costs (from EnergyConsumptionModel), market prices, scenario parameters
- **Algorithm**: Probabilistic forecasting using Gaussian Process Regression
- **Output**: Income stability score (0-1), Resilience_Index (0-1), income distribution (probabilistic)
- **Training**: Trained on synthetic income data derived from crop-energy-price relationships

**Explainability Module**
- **Input**: Trained model, input features, prediction output
- **Algorithm**: SHAP (SHapley Additive exPlanations) for tree-based models, LIME for others
- **Output**: Feature importance scores, top 3-5 influential factors, human-readable explanations
- **Integration**: Called after each model prediction to generate explanations

### Data Layer

**Data Ingestion Service**
- Parses CSV and JSON files
- Validates schema and data types
- Rejects datasets containing PII (checks for name, email, phone patterns)
- Stores validated data in database

**Database Schema**
- **water_data**: timestamp, groundwater_level, rainfall, irrigation_volume
- **crop_data**: timestamp, crop_type, yield, soil_quality, water_used
- **energy_data**: timestamp, demand_kwh, cost, source_type
- **income_data**: timestamp, household_id (anonymized), income, expenses
- **scenarios**: scenario_id, type, parameters, created_at, status
- **simulation_results**: result_id, scenario_id, model_outputs, aggregated_impacts

**Query Service**
- Provides data access methods for AI Models
- Supports filtering by date range, system type, scenario
- Handles database connection pooling

## Data Models

### Scenario Model
```python
class Scenario:
    scenario_id: str
    type: ScenarioType  # RAINFALL_CHANGE, INFRASTRUCTURE, CROP_PATTERN, POLICY
    parameters: Dict[str, Any]
    # Example parameters:
    # - rainfall_change_percent: float (-50 to +50)
    # - solar_pump_capacity_kw: float
    # - new_crop_distribution: Dict[str, float]
    # - subsidy_amount: float
    baseline_date_range: Tuple[datetime, datetime]
    status: Status  # PENDING, RUNNING, COMPLETED, FAILED
```

### Prediction Model
```python
class Prediction:
    model_name: str
    timestamp: datetime
    predicted_values: Dict[str, float]
    confidence_scores: Dict[str, float]  # 0-1 for each predicted value
    confidence_intervals: Dict[str, Tuple[float, float]]  # (lower, upper)
    feature_importance: List[Tuple[str, float]]  # top features with scores
```

### SimulationResult Model
```python
class SimulationResult:
    result_id: str
    scenario_id: str
    baseline_metrics: Dict[str, float]
    predicted_metrics: Dict[str, float]
    deltas: Dict[str, float]  # before - after
    cascading_impacts: List[CascadingImpact]
    explanations: Dict[str, str]  # human-readable per model
    generated_at: datetime
```

### CascadingImpact Model
```python
class CascadingImpact:
    source_system: str  # e.g., "water"
    target_system: str  # e.g., "crops"
    impact_magnitude: float  # quantified effect
    description: str  # e.g., "20% water reduction caused 15% yield decrease"
```

### VillageStatus Model
```python
class VillageStatus:
    timestamp: datetime
    water_status: Dict[str, float]  # groundwater_level, stress_index
    crop_status: Dict[str, float]  # current_yield, failure_risk
    energy_status: Dict[str, float]  # demand, cost
    income_status: Dict[str, float]  # stability_score, resilience_index
    overall_health_score: float  # 0-1 aggregate
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property Reflection

After analyzing all acceptance criteria, I identified several areas where properties can be consolidated:

**Confidence Score Properties (2.4, 4.4, 7.3, 8.5)**: All models require confidence scores between 0-1. These can be combined into a single property about all AI model outputs.

**Confidence Interval Properties (3.4, 5.4)**: Both crop and income models require valid confidence intervals. These can be combined into one property.

**Metamorphic Properties**: Several properties test that changes in inputs produce expected directional changes in outputs (2.2, 3.2, 3.5, 4.2, 4.5, 5.2). These are valuable and should remain separate as they test different model behaviors.

**Schema Validation Properties (2.5, 10.4)**: Both test that outputs conform to expected schemas. These can be combined.

**UI Rendering Properties (7.3, 7.5, 8.5, 9.5)**: Multiple properties test that UI displays certain elements. These can be consolidated where they test the same rendering behavior.

**Round-trip Properties (1.3, 9.4)**: Both test data persistence. These should remain separate as they test different data types.

After reflection, I'll write consolidated properties that eliminate redundancy while maintaining comprehensive coverage.

### Data Layer Properties

**Property 1: Data parsing handles valid formats**
*For any* valid CSV or JSON dataset with correct schema, parsing should succeed and return structured data without errors.
**Validates: Requirements 1.1**

**Property 2: Invalid data produces descriptive errors**
*For any* dataset with invalid fields, the error message should contain the names of the invalid fields.
**Validates: Requirements 1.2**

**Property 3: Data storage round-trip preserves data**
*For any* valid dataset, storing it to the database then retrieving it should return data equivalent to the original.
**Validates: Requirements 1.3**

**Property 4: Referential integrity is maintained**
*For any* set of related records across water, crop, energy, and income tables, all foreign key relationships should remain valid after storage.
**Validates: Requirements 1.4**

**Property 5: Date range queries return only matching records**
*For any* date range query with system type filter, all returned records should have timestamps within the range and match the specified system type.
**Validates: Requirements 1.5**

**Property 6: PII detection rejects sensitive data**
*For any* dataset containing patterns matching email addresses, phone numbers, or names, ingestion should fail with a privacy violation error.
**Validates: Requirements 11.2**

### AI Model Output Properties

**Property 7: All AI models provide confidence scores**
*For any* prediction from any AI model (Water, Crop, Energy, Income), the output should include confidence scores between 0 and 1 for each predicted value.
**Validates: Requirements 2.4, 4.4**

**Property 8: Confidence intervals have valid bounds**
*For any* prediction with confidence intervals (Crop, Income models), the lower bound should be less than or equal to the upper bound.
**Validates: Requirements 3.4, 5.4**

**Property 9: Model outputs conform to expected schema**
*For any* AI model output, the data structure should conform to the Prediction schema with all required fields present.
**Validates: Requirements 2.5, 10.4**

**Property 10: Bounded metrics stay within valid ranges**
*For any* prediction of Water_Stress_Index, crop failure risk, income stability score, or Resilience_Index, the value should be between 0 and 1.
**Validates: Requirements 2.3, 3.3, 5.1, 5.3**

### Water Model Properties

**Property 11: Water model produces forecasts beyond input timeframe**
*For any* historical water usage data ending at time T, the forecast should include predictions for times greater than T.
**Validates: Requirements 2.1**

**Property 12: Reduced rainfall decreases groundwater predictions**
*For any* baseline scenario and a modified scenario with reduced rainfall, the predicted groundwater levels in the modified scenario should be lower than the baseline.
**Validates: Requirements 2.2**

### Crop Model Properties

**Property 13: Crop model produces valid yield predictions**
*For any* valid combination of crop type, soil conditions, and water availability, the predicted yield should be a non-negative number.
**Validates: Requirements 3.1**

**Property 14: Reduced water availability decreases crop yields**
*For any* baseline scenario and a modified scenario with reduced water availability, the predicted crop yields in the modified scenario should be lower than or equal to the baseline.
**Validates: Requirements 3.2, 3.5**

### Energy Model Properties

**Property 15: Energy model produces valid demand predictions**
*For any* valid irrigation, household, and agricultural activity data, the predicted energy demand should be a non-negative number.
**Validates: Requirements 4.1**

**Property 16: Solar pumps reduce energy costs**
*For any* baseline scenario and a modified scenario with solar-powered irrigation pumps, the predicted energy costs in the modified scenario should be lower than the baseline.
**Validates: Requirements 4.2**

**Property 17: Energy cost equals demand times price**
*For any* energy demand prediction and pricing data, the calculated cost should equal demand multiplied by price (within rounding tolerance).
**Validates: Requirements 4.3**

**Property 18: Higher water usage increases energy demand**
*For any* two scenarios where scenario A has higher water usage than scenario B, the predicted energy demand for A should be greater than or equal to B.
**Validates: Requirements 4.5**

### Income Model Properties

**Property 19: Income model produces valid stability scores**
*For any* valid crop yields, energy costs, and market prices, the income stability score should be between 0 and 1.
**Validates: Requirements 5.1**

**Property 20: Adverse conditions reduce income stability**
*For any* baseline scenario and a modified scenario with lower crop yields or higher energy costs, the income stability score in the modified scenario should be lower than or equal to the baseline.
**Validates: Requirements 5.2**

**Property 21: Income model uses upstream model outputs**
*For any* simulation, changing the crop yield or energy cost outputs should result in different income predictions.
**Validates: Requirements 5.5**

### Simulation Engine Properties

**Property 22: Simulation engine accepts valid scenarios**
*For any* valid scenario type (rainfall change, infrastructure, crop pattern, policy) with valid parameters, the simulation engine should accept the scenario without error.
**Validates: Requirements 6.1**

**Property 23: All models execute during simulation**
*For any* scenario simulation, all four AI models (Water, Crop, Energy, Income) should be invoked and produce outputs.
**Validates: Requirements 6.2**

**Property 24: Cascading effects follow dependency order**
*For any* simulation, the Water model output should be available as input to the Crop model, Crop and Water outputs to the Energy model, and all outputs to the Income model.
**Validates: Requirements 6.3**

**Property 25: Simulation results contain all model outputs**
*For any* completed simulation, the unified impact report should contain prediction results from all four models.
**Validates: Requirements 6.4**

**Property 26: Deltas equal predicted minus baseline**
*For any* simulation result, for each metric, the delta value should equal the predicted value minus the baseline value (within rounding tolerance).
**Validates: Requirements 6.5**

### Explainability Properties

**Property 27: Feature importance is computed for all predictions**
*For any* AI model prediction, the explainability module should generate feature importance scores.
**Validates: Requirements 7.1**

**Property 28: Top factors list contains 3-5 items**
*For any* prediction explanation, the list of top influential factors should contain between 3 and 5 items.
**Validates: Requirements 7.2**

**Property 29: Explanations are non-empty**
*For any* prediction, the human-readable explanation should be a non-empty string.
**Validates: Requirements 7.4**

### Frontend Properties

**Property 30: Time-series charts include all systems**
*For any* historical data visualization, the rendered charts should contain data points for water, crops, energy, and income systems.
**Validates: Requirements 8.2**

**Property 31: Comparison charts show baseline and predicted values**
*For any* simulation result visualization, the before-vs-after charts should display both baseline and predicted values for each metric.
**Validates: Requirements 8.3**

**Property 32: Risk heatmaps distinguish high-risk areas**
*For any* village status with varying risk levels, the heatmap should use different visual indicators (colors) for high-risk versus low-risk areas.
**Validates: Requirements 8.4**

**Property 33: Predictions display with confidence and explanations**
*For any* prediction visualization in the dashboard, both confidence scores and explanation text should be present in the rendered output.
**Validates: Requirements 7.3, 8.5**

**Property 34: Low confidence predictions show warnings**
*For any* prediction with confidence score below 0.6, warning indicators should be present in the rendered output.
**Validates: Requirements 7.5**

**Property 35: Scenario interface renders appropriate input fields**
*For any* selected scenario type, the rendered form should contain input fields relevant to that scenario type (e.g., rainfall percentage for rainfall scenarios).
**Validates: Requirements 9.2**

**Property 36: Invalid inputs produce error messages**
*For any* scenario submission with invalid parameter values, error messages should be displayed in the UI.
**Validates: Requirements 9.3**

**Property 37: Scenario save-load round-trip preserves data**
*For any* scenario configuration, saving it then loading it should return a configuration equivalent to the original.
**Validates: Requirements 9.4**

**Property 38: Running scenarios display progress indicators**
*For any* scenario with status "RUNNING", progress indicators should be visible in the UI.
**Validates: Requirements 9.5**

### Backend API Properties

**Property 39: Unauthenticated requests return 401**
*For any* API request without valid authentication credentials, the response should have HTTP status 401 or 403.
**Validates: Requirements 10.2**

**Property 40: Invalid requests return 400 with error details**
*For any* API request with invalid payload data, the response should have HTTP status 400 and include descriptive error messages.
**Validates: Requirements 10.3**

**Property 41: API responses include CORS headers**
*For any* cross-origin API request from the frontend domain, the response should include appropriate CORS headers.
**Validates: Requirements 10.5**

**Property 42: Decision-support labels are present**
*For any* prediction displayed in the dashboard, the label text should contain language indicating the output is for decision-support, not prescriptive.
**Validates: Requirements 11.5**

### Deployment Properties

**Property 43: Multi-village data isolation**
*For any* two village instances A and B, querying data for village A should never return records belonging to village B.
**Validates: Requirements 12.3**

**Property 44: Concurrent simulations do not interfere**
*For any* two simulations running concurrently for different scenarios, the results of simulation A should not be affected by the execution of simulation B.
**Validates: Requirements 12.5**

## Error Handling

### Data Layer Errors
- **Invalid Schema**: Return 400 with field-level validation errors
- **PII Detection**: Return 403 with privacy violation message
- **Database Connection**: Retry with exponential backoff, return 503 if persistent
- **Referential Integrity Violation**: Rollback transaction, return 400 with constraint details

### AI Model Errors
- **Missing Input Features**: Return 400 with list of missing features
- **Prediction Failure**: Log error details, return 500 with generic message to user
- **Low Confidence**: Include warning in response but still return prediction
- **Model Not Loaded**: Return 503 with service unavailable message

### Simulation Engine Errors
- **Invalid Scenario Parameters**: Return 400 with parameter validation errors
- **Model Orchestration Failure**: Rollback to baseline, return 500 with partial results if available
- **Timeout**: Return 408 with progress indicator showing how far simulation proceeded
- **Cascading Failure**: Identify which model failed, return partial results from successful models

### Frontend Errors
- **API Request Failure**: Display user-friendly error message, offer retry option
- **Rendering Error**: Log to console, display fallback UI component
- **Invalid User Input**: Highlight problematic fields, show inline validation messages
- **Network Timeout**: Display timeout message, offer to retry or save scenario for later

### General Error Handling Principles
- All errors include correlation IDs for tracing
- Sensitive error details logged server-side only
- User-facing messages are non-technical and actionable
- Errors include suggested next steps when possible
- Critical errors trigger alerts to system administrators

## Testing Strategy

### Dual Testing Approach

The testing strategy employs both unit tests and property-based tests as complementary approaches:

**Unit Tests** focus on:
- Specific examples demonstrating correct behavior
- Edge cases (empty datasets, boundary values, extreme scenarios)
- Error conditions and exception handling
- Integration points between components
- UI component rendering with specific props

**Property-Based Tests** focus on:
- Universal properties that hold across all inputs
- Comprehensive input coverage through randomization
- Metamorphic relationships between inputs and outputs
- Invariants that must be preserved
- Round-trip properties for serialization/deserialization

Both approaches are necessary for comprehensive coverage. Unit tests catch concrete bugs in specific scenarios, while property tests verify general correctness across the input space.

### Property-Based Testing Configuration

**Library Selection:**
- **Python Backend/AI Models**: Use Hypothesis for property-based testing
- **TypeScript/JavaScript Frontend**: Use fast-check for property-based testing

**Test Configuration:**
- Each property test must run minimum 100 iterations to ensure adequate randomization coverage
- Each test must include a comment tag referencing the design document property
- Tag format: `# Feature: village-twin-digital-twin, Property N: [property text]`

**Property Test Implementation:**
- Each correctness property from this design document must be implemented as a single property-based test
- Tests should generate random valid inputs using the testing library's generators
- Tests should verify the property holds for all generated inputs
- Failed tests should shrink to minimal failing examples for debugging

### Test Organization

**Data Layer Tests:**
- Unit tests: Test specific CSV/JSON parsing examples, database connection handling
- Property tests: Properties 1-6 (parsing, round-trip, referential integrity, PII detection)

**AI Model Tests:**
- Unit tests: Test specific crop types, known water scenarios, edge cases (zero rainfall, maximum stress)
- Property tests: Properties 7-21 (confidence scores, metamorphic relationships, cascading effects)

**Simulation Engine Tests:**
- Unit tests: Test specific scenario configurations, error handling
- Property tests: Properties 22-26 (scenario acceptance, model orchestration, delta calculations)

**Explainability Tests:**
- Unit tests: Test SHAP/LIME integration with specific models
- Property tests: Properties 27-29 (feature importance generation, explanation format)

**Frontend Tests:**
- Unit tests: Test component rendering with specific props, user interactions
- Property tests: Properties 30-38 (chart rendering, validation, round-trip)

**Backend API Tests:**
- Unit tests: Test specific endpoint behaviors, authentication flows
- Property tests: Properties 39-42 (error responses, CORS, schema validation)

**Integration Tests:**
- End-to-end scenario execution from API to database
- Multi-model cascading simulation flows
- Frontend-backend integration with real API calls

**Deployment Tests:**
- Docker container build and startup
- Multi-village data isolation verification (Property 43)
- Concurrent simulation execution (Property 44)

### Example Property Test Structure

```python
# Feature: village-twin-digital-twin, Property 3: Data storage round-trip preserves data
@given(st.data_frames(columns=[
    column('timestamp', dtype=datetime),
    column('groundwater_level', elements=st.floats(min_value=0, max_value=100)),
    column('rainfall', elements=st.floats(min_value=0, max_value=500))
]))
def test_data_storage_roundtrip(water_data):
    # Store data
    data_layer.store(water_data)
    
    # Retrieve data
    retrieved = data_layer.query_all()
    
    # Verify equivalence
    assert retrieved.equals(water_data)
```

### Test Coverage Goals

- **Line Coverage**: Minimum 80% for all Python backend code
- **Branch Coverage**: Minimum 70% for conditional logic
- **Property Coverage**: 100% of design document properties implemented as tests
- **Integration Coverage**: All API endpoints tested with valid and invalid inputs
- **UI Coverage**: All user-facing components tested for rendering and interaction

### Continuous Testing

- All tests run on every commit via CI/CD pipeline
- Property tests run with 100 iterations in CI, 1000 iterations nightly
- Failed property tests automatically shrink to minimal examples
- Test results include property coverage report
- Performance benchmarks track simulation execution time
