import asyncio

from fastapi import APIRouter, HTTPException, Query

from app.services.flatten import build_dynamic_columns, flatten_interview
from app.services.ssaw_client import get_interview_details, list_interviews

router = APIRouter(prefix="/api/data", tags=["data"])


@router.get("/{questionnaire_id}")
async def get_submissions(
    questionnaire_id: str,
    workspace: str | None = Query(default=None),
    limit: int = Query(default=200, le=1000),
):
    """
    Retourne toutes les interviews soumises pour un questionnaire donné
    (dans un workspace donné), aplaties dynamiquement + la liste des colonnes
    détectées. Le frontend s'en sert pour construire automatiquement le tableau.
    """
    try:
        interviews = list_interviews(questionnaire_id=questionnaire_id, workspace=workspace)[:limit]
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Erreur liste interviews: {exc}")

    if not interviews:
        return {"columns": [], "rows": [], "debug_interviews_found": 0}

    async def fetch_row(meta: dict) -> dict:
        answers = await asyncio.to_thread(get_interview_details, meta["interview_id"], workspace)
        return flatten_interview(meta, answers)

    tasks = [fetch_row(meta) for meta in interviews]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    rows = []
    errors = []
    for r in results:
        if isinstance(r, Exception):
            errors.append(str(r))  # ⚠️ DEBUG temporaire — à retirer une fois le bug identifié
            continue
        rows.append(r)

    columns = build_dynamic_columns(rows)
    return {
        "columns": columns,
        "rows": rows,
        "debug_interviews_found": len(interviews),  # ⚠️ DEBUG temporaire
        "debug_errors": errors,  # ⚠️ DEBUG temporaire
    }
