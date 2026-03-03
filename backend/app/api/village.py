from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import VillageStatus
from app.services.village_service import VillageService

router = APIRouter()

@router.get("/status", response_model=VillageStatus)
async def get_village_status(village_id: str = "default", db: Session = Depends(get_db)):
    """
    Get current village status across all systems.
    """
    try:
        service = VillageService(db)
        status = service.get_current_status(village_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
