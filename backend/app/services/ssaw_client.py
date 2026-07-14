"""
Wrapper autour de Survey Solutions.

Basé sur une lecture directe du code source du package `ssaw` (v0.8, extrait
et inspecté le 14/07/2026), pas seulement sur sa documentation -- pour éviter
les suppositions sur les noms exacts des champs/méthodes.
"""
from __future__ import annotations

import ssaw
import urllib3
from ssaw import InterviewsApi, QuestionnairesApi, WorkspacesApi

from app.config import settings

# ---------------------------------------------------------------------------
# ⚠️ CONTOURNEMENT TEMPORAIRE — certificat SSL expiré sur
# surveysolution.fidarca.org (constaté le 14/07/2026).
# À RETIRER dès que le certificat est renouvelé côté serveur.
# ---------------------------------------------------------------------------
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

_client = ssaw.Client(
    settings.ss_full_url,
    settings.ss_username,
    settings.ss_password,
    workspace=settings.ss_workspace,
)
_client.session.verify = False  # ⚠️ voir note SSL ci-dessus
# ---------------------------------------------------------------------------


def list_workspaces() -> list[dict]:
    """Retourne la liste des workspaces disponibles sur le serveur."""
    result = []
    for w in WorkspacesApi(_client).get_list():
        result.append({"name": w.name, "display_name": w.display_name})
    return result


def list_questionnaires(workspace: str | None = None) -> list[dict]:
    """Retourne la liste des questionnaires disponibles pour un workspace donné."""
    result = []
    for q in QuestionnairesApi(_client, workspace=workspace).get_list():
        result.append(
            {
                "questionnaire_id": q.questionnaire_id,
                "version": q.version,
                "title": q.title,
                "variable": getattr(q, "variable", None),
            }
        )
    return result


def list_interviews(questionnaire_id: str | None = None, workspace: str | None = None) -> list[dict]:
    """Retourne la liste des interviews (métadonnées + statut) pour un workspace donné."""
    kwargs = {}
    if questionnaire_id:
        kwargs["questionnaire_id"] = questionnaire_id

    fields = [
        "id",
        "questionnaire_id",
        "status",
        "responsible_name",
        "update_date_utc",
    ]

    result = []
    for i in InterviewsApi(_client, workspace=workspace).get_list(fields=fields, **kwargs):
        result.append(
            {
                "interview_id": i.id,
                "questionnaire_id": getattr(i, "questionnaire_id", None),
                "status": getattr(i, "status", None),
                "responsible": getattr(i, "responsible_name", None),
                "update_date": str(getattr(i, "update_date_utc", "")),
            }
        )
    return result


def get_interview_details(interview_id: str, workspace: str | None = None) -> list[dict]:
    """
    Retourne la liste des réponses {variable, answer, roster_vector} pour une
    interview.

    ⚠️ On n'utilise PAS `InterviewsApi.get_info()` de ssaw : cette méthode
    utilise un modèle Pydantic qui exige que chaque réponse soit une chaîne
    non-nulle (`answer: str`), et plante dès qu'UNE SEULE question de
    l'interview n'a pas de réponse (valeur JSON `null` -- ce qui est
    fréquent et normal, ex. questions non répondues, sautées par la logique
    du questionnaire, etc.). Une seule réponse vide casse alors TOUTE
    l'interview. On appelle donc directement le même endpoint REST, via la
    session déjà authentifiée de ssaw (`_client.session`), avec un parsing
    plus tolérant.
    """
    ws = workspace or settings.ss_workspace
    url = f"{settings.ss_server_url.rstrip('/')}/{ws}/api/v1/interviews/{interview_id}"

    resp = _client.session.get(url)
    resp.raise_for_status()
    data = resp.json()

    result = []
    for ans in data.get("Answers", []):
        variable = ans.get("VariableName")
        if not variable:
            continue

        raw_answer = ans.get("Answer")
        question_id = ans.get("QuestionId") or {}
        roster_vector = question_id.get("RosterVector")

        result.append(
            {
                "variable": variable,
                "answer": "" if raw_answer is None else raw_answer,
                "roster_vector": roster_vector,
            }
        )
    return result
