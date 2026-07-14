"""
Aplatissement (flatten) des réponses Survey Solutions, même logique que pour
kobo-dashboard : on ne fige pas les colonnes, on les déduit dynamiquement de
ce que contient chaque interview.
"""
from __future__ import annotations


def flatten_interview(meta: dict, answers: list[dict]) -> dict:
    """Transforme les métadonnées + réponses d'une interview en une ligne plate."""
    row: dict = {
        "interview_id": meta.get("interview_id"),
        "status": meta.get("status"),
        "responsible": meta.get("responsible"),
        "update_date": meta.get("update_date"),
    }

    for ans in answers:
        variable = ans.get("variable")
        if not variable:
            continue

        # Si la question est dans un roster (répétition), on préfixe
        # la colonne avec l'index pour éviter les collisions de noms.
        roster_vector = ans.get("roster_vector") or []
        if roster_vector:
            suffix = "_".join(str(i) for i in roster_vector)
            column = f"{variable}__{suffix}"
        else:
            column = variable

        row[column] = ans.get("answer")

    return row


def build_dynamic_columns(rows: list[dict]) -> list[str]:
    """Déduit la liste ordonnée des colonnes à partir de toutes les lignes."""
    columns: list[str] = []
    seen = set()
    for row in rows:
        for key in row.keys():
            if key not in seen:
                seen.add(key)
                columns.append(key)
    return columns
