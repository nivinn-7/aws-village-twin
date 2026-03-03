# Implementation Plan: VillageTwin AI Digital Twin

## Overview

This implementation plan breaks down the VillageTwin AI system into incremental coding tasks. The approach follows a bottom-up strategy: first establishing the data layer and core AI models, then building the simulation engine, backend API, and finally the frontend interface. Each task builds on previous work, with property-based tests integrated throughout to validate correctness early.

The implementation uses Python with FastAPI for the backend, React with TypeScript for the frontend, and Hypothesis/fast-check for property-based testing.

## Tasks

- [ ] 1. Set up project structure and development environment
  - Create directory structure: `/backend`, `/frontend`, `/data`, `/models`, `/tests`
  - Set up Python virtual environment with dependencies: FastAPI, Scikit-learn, Prophet, Pandas, NumPy, Hypothesis, SHAP, LIME
  - Initialize React TypeScript project with Tailwind CSS, Recharts, fast-check
  - Configure SQLite database for development
  - Set up pytest and jest test frameworks
  - Create Docker configuration files for containerization
  - _Requirements: 12.1_

- [ ] 2. Implement data layer foundation
  - [ ] 2.1 Create database schema and models
    - Define SQLAlchemy models for water_data, crop_data, energy_data, income_data, scenarios, simulation_results tables
    - Implement foreign key relationships and indexes
    - Create database migration scripts
    - _Requirements: 1.3, 1.4_
  
  - [ ] 2.2 Implement data ingestion service
    - Write CSV parser with schema validation
    - Write JSON parser with schema validation
    - Implement PII detection using regex patterns for email, phone, names
    - Create data validation functions for each data type
    - _Requirements: 1.1, 1.2, 11.2_
  
  - [ ] 2.3 Write property tests for data layer
    - **Property 1: Data parsing handles valid formats**
    - **Property 2: Invalid data produces descriptive errors**
    - **Property 3: Data storage round-trip preserves data**
    - **Property 6: PII detection rejects sensitive data**
    - **Validates: Requirements 1.1, 1.2, 1.3, 11.2**
  
  - [ ] 2.4 Implement query service
    - Create methods for querying by date range and system type
    - Implement database connection pooling
    - Add query result caching for performance
    - _Requirements: 1.5_
  
  - [ ] 2.5 Write property tests for query service
    - **Property 5: Date range queries return only matching records**
    - **Property 4: Referential integrity is maintained**
    - **Validates: Requirements 1.4, 1.5**

- [ ] 3. Checkpoint - Verify data layer functionality
  - Ensure all data layer tests pass
  - Manually test data ingestion with sample CSV/JSON files
  - Verify database schema is correctly created
  - Ask the user if questions arise

- [ ] 4. Implement Water Usage Model
  - [ ] 4.1 Create WaterUsageModel class
    - Implement time-series forecasting using Prophet
    - Add Scikit-learn regression for water stress calculation
    - Create methods for scenario parameter injection
    - Calculate Water_Stress_Index (0-1 scale) based on groundwater levels
    - Generate confidence scores for predictions
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [ ] 4.2 Train water model on synthetic data
    - Generate synthetic village water usage dataset with seasonal patterns
    - Train Prophet model on historical data
    - Validate model performance on holdout set
    - Save trained model artifacts
    - _Requirements: 2.1_
  
  - [ ] 4.3 Write property tests for water model
    - **Property 7: All AI models provide confidence scores** (Water model portion)
    - **Property 10: Bounded metrics stay within valid ranges** (Water_Stress_Index)
    - **Property 11: Water model produces forecasts beyond input timeframe**
    - **Property 12: Reduced rainfall decreases groundwater predictions**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4**
  
  - [ ] 4.4 Write unit tests for water model edge cases
    - Test zero rainfall scenario
    - Test extreme drought conditions
    - Test missing data handling
    - _Requirements: 2.1, 2.2_

- [ ] 5. Implement Crop Yield Model
  - [ ] 5.1 Create CropYieldModel class
    - Implement Random Forest Regression using Scikit-learn
    - Create feature engineering for crop-water-soil relationships
    - Add methods to accept water availability from WaterUsageModel
    - Calculate crop failure risk as probability score
    - Generate confidence intervals for predictions
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ] 5.2 Train crop model on public agricultural data
    - Load public agricultural datasets
    - Engineer features: crop type, soil quality, water availability, temperature
    - Train Random Forest model
    - Validate model performance
    - Save trained model artifacts
    - _Requirements: 3.1_
  
  - [ ] 5.3 Write property tests for crop model
    - **Property 7: All AI models provide confidence scores** (Crop model portion)
    - **Property 8: Confidence intervals have valid bounds**
    - **Property 10: Bounded metrics stay within valid ranges** (crop failure risk)
    - **Property 13: Crop model produces valid yield predictions**
    - **Property 14: Reduced water availability decreases crop yields**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

- [ ] 6. Implement Energy Consumption Model
  - [ ] 6.1 Create EnergyConsumptionModel class
    - Implement Linear Regression with feature engineering
    - Create methods to integrate water usage patterns for irrigation energy
    - Calculate total energy costs based on demand and pricing
    - Generate confidence scores for predictions
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  
  - [ ] 6.2 Train energy model on public energy data
    - Load public energy consumption datasets
    - Engineer features: irrigation activity, household count, water pumping needs
    - Train Linear Regression model
    - Validate model performance
    - Save trained model artifacts
    - _Requirements: 4.1_
  
  - [ ] 6.3 Write property tests for energy model
    - **Property 7: All AI models provide confidence scores** (Energy model portion)
    - **Property 15: Energy model produces valid demand predictions**
    - **Property 16: Solar pumps reduce energy costs**
    - **Property 17: Energy cost equals demand times price**
    - **Property 18: Higher water usage increases energy demand**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5**

- [ ] 7. Implement Income and Livelihood Model
  - [ ] 7.1 Create IncomeLivelihoodModel class
    - Implement Gaussian Process Regression for probabilistic forecasting
    - Create methods to aggregate inputs from Crop and Energy models
    - Calculate income stability score (0-1 scale)
    - Calculate Resilience_Index (0-1 scale)
    - Generate probabilistic income forecasts with confidence intervals
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_
  
  - [ ] 7.2 Train income model on synthetic data
    - Generate synthetic income data from crop-energy-price relationships
    - Train Gaussian Process model
    - Validate model performance
    - Save trained model artifacts
    - _Requirements: 5.1_
  
  - [ ] 7.3 Write property tests for income model
    - **Property 7: All AI models provide confidence scores** (Income model portion)
    - **Property 8: Confidence intervals have valid bounds** (Income model portion)
    - **Property 10: Bounded metrics stay within valid ranges** (stability score, resilience index)
    - **Property 19: Income model produces valid stability scores**
    - **Property 20: Adverse conditions reduce income stability**
    - **Property 21: Income model uses upstream model outputs**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4, 5.5**

- [ ] 8. Checkpoint - Verify all AI models work independently
  - Ensure all model tests pass
  - Manually test each model with sample inputs
  - Verify model outputs conform to expected schemas
  - Ask the user if questions arise

- [ ] 9. Implement Explainability Module
  - [ ] 9.1 Create ExplainabilityModule class
    - Integrate SHAP for tree-based models (Random Forest)
    - Integrate LIME for other model types
    - Implement feature importance calculation
    - Create method to identify top 3-5 influential factors
    - Generate human-readable explanations from feature importance
    - _Requirements: 7.1, 7.2, 7.4_
  
  - [ ] 9.2 Write property tests for explainability module
    - **Property 27: Feature importance is computed for all predictions**
    - **Property 28: Top factors list contains 3-5 items**
    - **Property 29: Explanations are non-empty**
    - **Validates: Requirements 7.1, 7.2, 7.4**
  
  - [ ] 9.3 Write unit tests for explainability edge cases
    - Test with models having single feature
    - Test with highly correlated features
    - Test explanation text generation
    - _Requirements: 7.1, 7.4_

- [ ] 10. Implement Simulation Engine
  - [ ] 10.1 Create Scenario model and types
    - Define Scenario dataclass with type, parameters, status
    - Create ScenarioType enum: RAINFALL_CHANGE, INFRASTRUCTURE, CROP_PATTERN, POLICY
    - Implement scenario parameter validation
    - _Requirements: 6.1_
  
  - [ ] 10.2 Implement ScenarioInjector
    - Create methods to modify baseline data based on scenario type
    - Implement rainfall change logic (multiply water availability)
    - Implement infrastructure change logic (solar pump parameters)
    - Implement crop pattern change logic (modify crop distribution)
    - Implement policy intervention logic (subsidy adjustments)
    - _Requirements: 6.1, 6.2_
  
  - [ ] 10.3 Implement ModelOrchestrator
    - Create orchestration logic to execute models in dependency order: Water → Crop → Energy → Income
    - Implement data passing between models (Water output → Crop input, etc.)
    - Add error handling and rollback for model failures
    - Track execution progress for long-running simulations
    - _Requirements: 6.2, 6.3_
  
  - [ ] 10.4 Implement ImpactAggregator
    - Create methods to collect predictions from all models
    - Compute before-and-after deltas for each metric
    - Generate unified SimulationResult with cascading impacts
    - Integrate explainability results into final report
    - _Requirements: 6.4, 6.5_
  
  - [ ] 10.5 Write property tests for simulation engine
    - **Property 22: Simulation engine accepts valid scenarios**
    - **Property 23: All models execute during simulation**
    - **Property 24: Cascading effects follow dependency order**
    - **Property 25: Simulation results contain all model outputs**
    - **Property 26: Deltas equal predicted minus baseline**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**
  
  - [ ] 10.6 Write unit tests for simulation engine error handling
    - Test model failure scenarios
    - Test invalid scenario parameters
    - Test timeout handling
    - _Requirements: 6.1, 6.2_

- [ ] 11. Checkpoint - Verify end-to-end simulation flow
  - Ensure all simulation engine tests pass
  - Manually run complete simulation with all four models
  - Verify cascading effects are correctly tracked
  - Ask the user if questions arise

- [ ] 12. Implement Backend API with FastAPI
  - [ ] 12.1 Create API router and endpoints
    - Implement POST `/data/ingest` for data upload
    - Implement POST `/scenarios/submit` for scenario submission
    - Implement GET `/scenarios/{id}/results` for result retrieval
    - Implement GET `/village/status` for current village status
    - Add request/response models using Pydantic
    - _Requirements: 10.1, 10.4_
  
  - [ ] 12.2 Implement authentication and authorization
    - Add JWT-based authentication middleware
    - Implement token validation
    - Add role-based access control (admin, viewer)
    - _Requirements: 10.2_
  
  - [ ] 12.3 Add CORS and error handling
    - Configure CORS middleware for frontend domain
    - Implement global exception handler
    - Add request validation with descriptive error messages
    - Return appropriate HTTP status codes (400, 401, 403, 500, 503)
    - _Requirements: 10.3, 10.5_
  
  - [ ] 12.4 Integrate simulation engine with API
    - Connect scenario submission endpoint to SimulationEngine
    - Implement async task execution for long-running simulations
    - Add progress tracking and status updates
    - Store simulation results in database
    - _Requirements: 6.1, 6.2_
  
  - [ ] 12.5 Write property tests for backend API
    - **Property 9: Model outputs conform to expected schema**
    - **Property 39: Unauthenticated requests return 401**
    - **Property 40: Invalid requests return 400 with error details**
    - **Property 41: API responses include CORS headers**
    - **Validates: Requirements 10.2, 10.3, 10.4, 10.5**
  
  - [ ] 12.6 Write integration tests for API endpoints
    - Test complete data ingestion flow
    - Test complete scenario submission and result retrieval flow
    - Test authentication flows
    - _Requirements: 10.1, 10.2_

- [ ] 13. Implement Frontend Dashboard Component
  - [ ] 13.1 Create VillageOverview component
    - Display current status for water, crops, energy, income systems
    - Show overall health score
    - Fetch data from `/village/status` API endpoint
    - Add loading and error states
    - _Requirements: 8.1_
  
  - [ ] 13.2 Create TimeSeriesChart component
    - Implement time-series visualization using Recharts
    - Support multiple data series (water, crops, energy, income)
    - Add interactive tooltips and legends
    - Fetch historical data from backend
    - _Requirements: 8.2_
  
  - [ ] 13.3 Create ComparisonChart component
    - Implement before-vs-after comparison visualization
    - Display baseline and predicted values side-by-side
    - Show delta values with color coding (positive/negative)
    - Include confidence scores in tooltips
    - _Requirements: 8.3_
  
  - [ ] 13.4 Create RiskHeatmap component
    - Implement heatmap visualization using color gradients
    - Map risk levels to colors (green=low, yellow=medium, red=high)
    - Display risk indicators for water stress, crop failure, income vulnerability
    - Add interactive hover details
    - _Requirements: 8.4_
  
  - [ ] 13.5 Create PredictionDisplay component
    - Display AI predictions with confidence scores
    - Show explainability information (top factors, feature importance)
    - Add warning indicators for low confidence predictions (< 0.6)
    - Display decision-support disclaimer labels
    - _Requirements: 7.3, 7.5, 8.5, 11.5_
  
  - [ ] 13.6 Write property tests for dashboard components
    - **Property 30: Time-series charts include all systems**
    - **Property 31: Comparison charts show baseline and predicted values**
    - **Property 32: Risk heatmaps distinguish high-risk areas**
    - **Property 33: Predictions display with confidence and explanations**
    - **Property 34: Low confidence predictions show warnings**
    - **Property 42: Decision-support labels are present**
    - **Validates: Requirements 7.3, 7.5, 8.2, 8.3, 8.4, 8.5, 11.5**

- [ ] 14. Implement Frontend Scenario Interface Component
  - [ ] 14.1 Create ScenarioSelector component
    - Display four scenario types with descriptions
    - Implement scenario type selection UI
    - Add scenario naming and save functionality
    - _Requirements: 9.1_
  
  - [ ] 14.2 Create ScenarioForm component
    - Implement dynamic form rendering based on scenario type
    - Add input fields for rainfall change percentage
    - Add input fields for solar pump capacity
    - Add input fields for crop distribution changes
    - Add input fields for policy/subsidy parameters
    - Implement client-side validation with error messages
    - _Requirements: 9.2, 9.3_
  
  - [ ] 14.3 Create ScenarioExecution component
    - Implement scenario submission to backend API
    - Display progress indicators during simulation
    - Show estimated completion time
    - Handle errors and display user-friendly messages
    - Poll for simulation status updates
    - _Requirements: 9.5_
  
  - [ ] 14.4 Implement scenario persistence
    - Create methods to save scenarios to backend
    - Create methods to load saved scenarios
    - Display list of saved scenarios
    - _Requirements: 9.4_
  
  - [ ] 14.5 Write property tests for scenario interface
    - **Property 35: Scenario interface renders appropriate input fields**
    - **Property 36: Invalid inputs produce error messages**
    - **Property 37: Scenario save-load round-trip preserves data**
    - **Property 38: Running scenarios display progress indicators**
    - **Validates: Requirements 9.2, 9.3, 9.4, 9.5**
  
  - [ ] 14.6 Write unit tests for scenario form validation
    - Test validation for each scenario type
    - Test boundary values (min/max percentages)
    - Test error message display
    - _Requirements: 9.3_

- [ ] 15. Checkpoint - Verify frontend-backend integration
  - Ensure all frontend tests pass
  - Manually test complete user flow: view dashboard → configure scenario → run simulation → view results
  - Verify API integration works correctly
  - Test error handling and edge cases
  - Ask the user if questions arise

- [ ] 16. Implement multi-village support and deployment features
  - [ ] 16.1 Add village instance isolation
    - Modify database schema to include village_id in all tables
    - Update all queries to filter by village_id
    - Add village management API endpoints
    - Implement village-specific authentication
    - _Requirements: 12.3_
  
  - [ ] 16.2 Write property tests for multi-village isolation
    - **Property 43: Multi-village data isolation**
    - **Validates: Requirements 12.3**
  
  - [ ] 16.3 Implement concurrent simulation support
    - Add task queue for simulation execution (using Celery or similar)
    - Implement worker processes for parallel execution
    - Add simulation result caching
    - Ensure thread-safe model access
    - _Requirements: 12.5_
  
  - [ ] 16.4 Write property tests for concurrent execution
    - **Property 44: Concurrent simulations do not interfere**
    - **Validates: Requirements 12.5**
  
  - [ ] 16.5 Create Docker deployment configuration
    - Write Dockerfile for backend service
    - Write Dockerfile for frontend service
    - Create docker-compose.yml for local deployment
    - Add environment variable configuration
    - Document deployment steps
    - _Requirements: 12.1_
  
  - [ ] 16.6 Write deployment verification tests
    - Test Docker container builds successfully
    - Test containers start and respond to health checks
    - Test inter-container communication
    - _Requirements: 12.1_

- [ ] 17. Final integration and polish
  - [ ] 17.1 Add comprehensive logging
    - Implement structured logging for all backend services
    - Add correlation IDs for request tracing
    - Log all AI model predictions with metadata
    - Add performance metrics logging
    - _Requirements: All_
  
  - [ ] 17.2 Optimize performance
    - Add database query optimization and indexing
    - Implement response caching for frequently accessed data
    - Optimize AI model inference time
    - Add frontend code splitting and lazy loading
    - _Requirements: 12.5_
  
  - [ ] 17.3 Create user documentation
    - Write API documentation using OpenAPI/Swagger
    - Create user guide for dashboard and scenario interface
    - Document deployment procedures (local and cloud)
    - Add troubleshooting guide
    - _Requirements: 12.4_
  
  - [ ] 17.4 Add monitoring and health checks
    - Implement health check endpoints for all services
    - Add metrics collection (Prometheus-compatible)
    - Create alerting rules for critical errors
    - Add performance dashboards
    - _Requirements: All_

- [ ] 18. Final checkpoint - Complete system verification
  - Run full test suite (unit tests + property tests)
  - Verify all 44 correctness properties pass
  - Perform end-to-end testing with realistic scenarios
  - Verify deployment works in Docker
  - Review code quality and documentation
  - Ask the user if questions arise

## Notes

- Each task references specific requirements for traceability
- Property tests validate universal correctness properties from the design document
- Unit tests validate specific examples and edge cases
- Checkpoints ensure incremental validation at key milestones
- The implementation follows dependency order: data layer → AI models → simulation engine → backend API → frontend
- All AI models are trained on synthetic or public data only, ensuring privacy compliance
