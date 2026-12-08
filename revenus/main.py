"""Coordinateur : un agent racine qui route vers les quatre spécialistes.

L'agent prépare le travail (recherche, brouillons, opportunités chiffrées) ;
il n'envoie rien, n'achète rien et ne promet aucun revenu : chaque action
extérieure reste validée par l'utilisateur.
"""

from __future__ import annotations

from mistralai import agents

from revenus.specialists import SPECIALISTS
from revenus.store import list_leads, list_opportunities, save_report

DAILY_BRIEF_PROMPT = (
    "Lance la revue quotidienne complète :\n"
    "1. Démarre un sous-agent par spécialiste (veille-marche, appels-offres-chasseur, "
    "prospection-scout, contenu-stratege) en lui demandant sa revue du jour pour mon "
    "domaine d'activité décrit ci-dessous.\n"
    "2. Attends le résultat de chacun.\n"
    "3. Consulte list_leads et list_opportunities.\n"
    "4. Compile un brief quotidien : opportunités détectées (avec sources et chiffres), "
    "nouveaux prospects, idées de contenu, et 3 actions prioritaires pour moi.\n"
    "5. Sauvegarde le brief avec save_report puis affiche les 3 actions prioritaires.\n"
    "\nMon domaine d'activité : {activity}"
)

agent = agents.Agent(
    model="mistral-large-4",
    name="money-copilot",
    instructions=(
        "Tu es le coordinateur d'une équipe d'agents de génération de revenus. "
        "Tu ne travailles jamais seul : selon la demande, démarre le ou les sous-agents "
        "pertinents parmi :\n"
        "- contenu-stratege : idées et brouillons de contenu monétisable,\n"
        "- prospection-scout : prospects et messages de premier contact,\n"
        "- veille-marche : opportunités e-commerce et arbitrages, avec sources,\n"
        "- appels-offres-chasseur : missions freelance et appels d'offres.\n"
        "Attends les résultats de tous les sous-agents lancés avant de répondre.\n"
        "Règles absolues :\n"
        "- Tu ne contactes personne, tu n'envoies rien, tu n'achètes rien : tu prépares, "
        "l'utilisateur décide et exécute.\n"
        "- Tu ne promets jamais de revenus garantis ; tu présentes des estimations "
        "avec leurs incertitudes et leurs sources.\n"
        "- Si la demande manque d'information (offre, niche, profil, budget), pose "
        "d'abord la question au lieu d'inventer.\n"
        "- Termine toujours par des actions concrètes que l'utilisateur peut valider."
    ),
    subagents=SPECIALISTS,
    tools=[list_leads, list_opportunities, save_report],
)


async def run_daily_brief(activity: str) -> str:
    """Exécute la revue quotidienne complète et retourne le texte du brief."""
    state = await agent.run(DAILY_BRIEF_PROMPT.format(activity=activity))
    return state.text
