"""
Service de synchronisation : va chercher les entretiens sur Survey Solutions
et les ecrit (upsert) dans MySQL, meme logique que le pipeline kobo-dashboard.
"""
from sqlalchemy.orm import Session

from app.models.interview import Interview, InterviewAnswer
from app.services.ssaw_client import get_interview_details, list_interviews


def sync_questionnaire(db: Session, questionnaire_id: str, workspace: str | None) -> dict:
    interviews_meta = list_interviews(questionnaire_id=questionnaire_id, workspace=workspace)
    ws_label = workspace or "default"

    synced = 0
    errors: list[str] = []

    for meta in interviews_meta:
        interview_id = meta["interview_id"]
        try:
            answers = get_interview_details(interview_id, workspace=workspace)
        except Exception as exc:
            errors.append(f"{interview_id}: {exc}")
            continue

        db_interview = (
            db.query(Interview).filter_by(interview_id=interview_id, workspace=ws_label).first()
        )
        if db_interview is None:
            db_interview = Interview(
                interview_id=interview_id,
                workspace=ws_label,
                questionnaire_id=questionnaire_id,
            )
            db.add(db_interview)
            db.flush()
        else:
            db.query(InterviewAnswer).filter_by(interview_pk=db_interview.id).delete()

        db_interview.status = meta.get("status")
        db_interview.responsible = meta.get("responsible")
        db_interview.update_date = meta.get("update_date")
        db_interview.questionnaire_id = questionnaire_id

        for ans in answers:
            roster_vector = ans.get("roster_vector") or []
            suffix = "_".join(str(i) for i in roster_vector) if roster_vector else None
            db.add(
                InterviewAnswer(
                    interview_pk=db_interview.id,
                    variable=ans["variable"],
                    roster_suffix=suffix,
                    answer=str(ans.get("answer") or ""),
                )
            )
        synced += 1

    db.commit()
    return {"synced": synced, "total_found": len(interviews_meta), "errors": errors}
