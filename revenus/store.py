"""Outils de persistance locaux pour les agents : leads, opportunités, rapports.

Tout est stocké dans `data/` (JSON + Markdown), versionné par l'utilisateur.
Les fonctions sont synchrones : le SDK les exécute dans un thread dédié.
"""

from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

from pydantic import Field

from mistralai import agents

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LEADS_FILE = DATA_DIR / "leads.json"
OPPORTUNITIES_FILE = DATA_DIR / "opportunities.json"
REPORTS_DIR = DATA_DIR / "reports"


def _read_json(path: Path, default: list) -> list:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def _write_json(path: Path, records: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def _slugify(text: str) -> str:
    normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", normalized.decode()).strip("-").lower()
    return slug[:60] or "sans-titre"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@agents.tool
def save_lead(
    name: Annotated[str, Field(description="Nom du contact ou de l'entreprise.")],
    company: str = "",
    contact_info: str = "",
    notes: str = "",
) -> str:
    """Enregistre un prospect qualifié dans le pipeline local (data/leads.json)."""
    leads = _read_json(LEADS_FILE, [])
    for lead in leads:
        if lead.get("name", "").casefold() == name.casefold():
            raise agents.ToolError(
                f"Le prospect « {name} » est déjà dans le pipeline. "
                "Utilise list_leads pour le vérifier avant d'ajouter."
            )
    leads.append(
        {
            "name": name,
            "company": company,
            "contact_info": contact_info,
            "notes": notes,
            "status": "nouveau",
            "created_at": _now_iso(),
        }
    )
    _write_json(LEADS_FILE, leads)
    return f"Prospect « {name} » enregistré ({len(leads)} leads au total)."


@agents.tool
def list_leads(status: str = "") -> list[dict]:
    """Liste les prospects du pipeline, optionnellement filtrés par statut."""
    leads = _read_json(LEADS_FILE, [])
    if status:
        leads = [lead for lead in leads if lead.get("status") == status]
    return leads


@agents.tool
def save_opportunity(
    title: Annotated[str, Field(description="Titre court de l'opportunité.")],
    kind: Annotated[
        str, Field(description="Catégorie : 'ecommerce', 'freelance', 'contenu', 'autre'.")
    ],
    details: Annotated[str, Field(description="Pourquoi c'est une opportunité, chiffrée si possible.")],
    source_url: str = "",
    estimated_value: str = "",
) -> str:
    """Enregistre une opportunité détectée (produit, mission, appel d'offres) dans data/opportunities.json."""
    opportunities = _read_json(OPPORTUNITIES_FILE, [])
    for opportunity in opportunities:
        if opportunity.get("title", "").casefold() == title.casefold():
            raise agents.ToolError(
                f"L'opportunité « {title} » est déjà enregistrée. "
                "Ajoute-en une nouvelle ou passe à la suivante."
            )
    opportunities.append(
        {
            "title": title,
            "kind": kind,
            "details": details,
            "source_url": source_url,
            "estimated_value": estimated_value,
            "created_at": _now_iso(),
        }
    )
    _write_json(OPPORTUNITIES_FILE, opportunities)
    return f"Opportunité « {title} » enregistrée ({len(opportunities)} au total)."


@agents.tool
def list_opportunities(kind: str = "") -> list[dict]:
    """Liste les opportunités enregistrées, optionnellement filtrées par catégorie."""
    opportunities = _read_json(OPPORTUNITIES_FILE, [])
    if kind:
        opportunities = [item for item in opportunities if item.get("kind") == kind]
    return opportunities


@agents.tool
def save_report(
    title: Annotated[str, Field(description="Titre du rapport.")],
    content: Annotated[str, Field(description="Contenu Markdown complet du rapport.")],
) -> str:
    """Sauvegarde un rapport Markdown dans data/reports/ et retourne son chemin."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    date_prefix = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = REPORTS_DIR / f"{date_prefix}-{_slugify(title)}.md"
    if path.exists():
        counter = 2
        while (REPORTS_DIR / f"{date_prefix}-{_slugify(title)}-{counter}.md").exists():
            counter += 1
        path = REPORTS_DIR / f"{date_prefix}-{_slugify(title)}-{counter}.md"
    path.write_text(f"# {title}\n\n{content}\n", encoding="utf-8")
    return f"Rapport sauvegardé : {path.relative_to(DATA_DIR.parent)}"
