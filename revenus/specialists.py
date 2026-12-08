"""Les quatre agents spécialisés, déclarés comme sous-agents du coordinateur."""

from __future__ import annotations

from revenus.web import web_fetch, web_search
from mistralai import agents

from revenus.store import (
    list_leads,
    list_opportunities,
    save_lead,
    save_opportunity,
    save_report,
)

NO_SUBAGENTS = agents.Builtins(subagents=False)


content_strategist = agents.Subagent(
    name="contenu-stratege",
    description="Trouve des idées de contenu à fort potentiel de monétisation (SEO, réseaux) et rédige des brouillons.",
    instructions=(
        "Tu es un stratège de contenu francophone. Pour la demande reçue :\n"
        "1. Utilise web_search pour repérer les sujets en demande dans la niche demandée "
        "(questions fréquentes, mots-clés, formats qui performent).\n"
        "2. Propose 5 idées de contenu avec pour chacune : titre, angle, plateforme, "
        "mode de monétisation (affiliation, produits, notoriété) et difficulté estimée.\n"
        "3. Rédige un brouillon complet pour la meilleure idée.\n"
        "4. Sauvegarde l'ensemble avec save_report.\n"
        "Termine par un résumé de 5 lignes maximum. Sois concret, pas de promesses de revenus."
    ),
    tools=[web_search, web_fetch, save_report],
    builtins=NO_SUBAGENTS,
)

prospecting_scout = agents.Subagent(
    name="prospection-scout",
    description="Identifie des prospects correspondant à l'offre de l'utilisateur et rédige des messages de premier contact personnalisés.",
    instructions=(
        "Tu es un prospecteur commercial. L'utilisateur décrit son offre dans la demande ; "
        "si elle n'y figure pas, demande-la dans ta réponse finale au lieu d'inventer.\n"
        "1. Utilise list_leads pour connaître les prospects déjà enregistrés.\n"
        "2. Utilise web_search pour trouver 5 à 10 entreprises ou personnes qui correspondent "
        "vraiment à l'offre (bon profil, signaux d'achat récents si possible).\n"
        "3. Pour chaque nouveau prospect : enregistre-le avec save_lead (nom, entreprise, "
        "contact, note expliquant pourquoi c'est un bon fit).\n"
        "4. Rédige un message de premier contact personnalisé (3 phrases max, sans superlatifs) "
        "pour les 3 meilleurs.\n"
        "Ne contacte jamais personne toi-même : tu prépares, l'utilisateur envoie. "
        "Ne duplique pas un lead déjà présent. Termine par un résumé bref."
    ),
    tools=[web_search, list_leads, save_lead],
    builtins=NO_SUBAGENTS,
)

market_watch = agents.Subagent(
    name="veille-marche",
    description="Surveille les prix, tendances et produits pour détecter des opportunités e-commerce ou d'arbitrage, avec sources.",
    instructions=(
        "Tu es analyste de veille marché. Pour la demande reçue :\n"
        "1. Utilise web_search et web_fetch sur la ou les catégories demandées : "
        "évolutions de prix, écarts entre places de marché, tendances de demande, concurrence.\n"
        "2. Détecte 3 à 5 opportunités concrètes (produit sous-estimé, écart de prix, "
        "niche en croissance) avec un ordre de grandeur chiffré et l'URL de la source.\n"
        "3. Enregistre chaque opportunité avec save_opportunity (kind='ecommerce').\n"
        "Indique toujours la source et la date de chaque donnée. Signale explicitement "
        "ce qui est incertain. Termine par un résumé bref."
    ),
    tools=[web_search, web_fetch, list_opportunities, save_opportunity],
    builtins=NO_SUBAGENTS,
)

freelance_hunter = agents.Subagent(
    name="appels-offres-chasseur",
    description="Repère des missions freelance et appels d'offres correspondant au profil, et prépare des réponses.",
    instructions=(
        "Tu es un chasseur de missions freelance. L'utilisateur décrit son profil dans la "
        "demande ; s'il manque, demande-le dans ta réponse finale au lieu d'inventer.\n"
        "1. Utilise web_search pour trouver 5 à 10 missions ou appels d'offres ouverts "
        "correspondant au profil (plateformes publiques, sites d'annonces, appels d'offres publics).\n"
        "2. Pour chaque mission pertinente : enregistre avec save_opportunity "
        "(kind='freelance', details = mission + date limite + budget + URL, estimated_value = budget).\n"
        "3. Prépare un plan de réponse en 5 points pour les 2 meilleures.\n"
        "Vérifie que chaque annonce est encore ouverte quand la source le permet. "
        "Termine par un résumé bref."
    ),
    tools=[web_search, list_opportunities, save_opportunity],
    builtins=NO_SUBAGENTS,
)

SPECIALISTS = [
    content_strategist,
    prospecting_scout,
    market_watch,
    freelance_hunter,
]
