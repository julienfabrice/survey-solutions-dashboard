from fastapi import APIRouter, HTTPException, Query

from app.services.ssaw_client import list_questionnaires, list_workspaces

router = APIRouter(prefix="/api", tags=["surveys"])


@router.get("/workspaces")
def get_workspaces():
    """Liste tous les workspaces disponibles sur le serveur Survey Solutions."""
    try:
        return list_workspaces()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur Survey Solutions: {exc}")


@router.get("/surveys/")
def get_surveys(workspace: str | None = Query(default=None)):
    """Liste tous les questionnaires disponibles pour un workspace donné."""
    try:
        return list_questionnaires(workspace=workspace)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur Survey Solutions: {exc}")
