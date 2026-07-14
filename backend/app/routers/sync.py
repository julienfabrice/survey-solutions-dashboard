from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.sync_service import sync_questionnaire

router = APIRouter(prefix="/api/sync", tags=["sync"])


@router.post("/{questionnaire_id}")
def sync(
    questionnaire_id: str,
    workspace: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    try:
        result = sync_questionnaire(db, questionnaire_id, workspace)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur synchronisation: {exc}")
    return result
