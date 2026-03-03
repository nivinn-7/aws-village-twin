from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import ScenarioCreate, ScenarioResponse, SimulationResultResponse
from app.services.scenario_service import ScenarioService

router = APIRouter()

@router.post("/submit", response_model=ScenarioResponse)
async def submit_scenario(scenario: ScenarioCreate, db: Session = Depends(get_db)):
    """
    Submit a new scenario for simulation.
    """
    try:
        service = ScenarioService(db)
        result = service.create_scenario(scenario)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

@router.get("/{scenario_id}/results", response_model=SimulationResultResponse)
async def get_scenario_results(scenario_id: str, db: Session = Depends(get_db)):
    """
    Retrieve simulation results for a completed scenario.
    """
    service = ScenarioService(db)
    result = service.get_results(scenario_id)
    if not result:
        raise HTTPException(status_code=404, detail="Results not found")
    return result

@router.get("/{scenario_id}", response_model=ScenarioResponse)
async def get_scenario(scenario_id: str, db: Session = Depends(get_db)):
    """
    Get scenario details and status.
    """
    service = ScenarioService(db)
    scenario = service.get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return scenario
