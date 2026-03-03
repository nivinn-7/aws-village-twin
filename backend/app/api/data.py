from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.schemas import DataIngestRequest
from app.services.data_service import DataService

router = APIRouter()

@router.post("/ingest")
async def ingest_data(request: DataIngestRequest, db: Session = Depends(get_db)):
    """
    Ingest village data from CSV or JSON format.
    Validates data structure and rejects PII.
    """
    try:
        data_service = DataService(db)
        result = data_service.ingest_data(
            data_type=request.data_type,
            data=request.data,
            village_id=request.village_id
        )
        return {
            "status": "success",
            "message": f"Ingested {result['count']} records",
            "data_type": request.data_type
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
