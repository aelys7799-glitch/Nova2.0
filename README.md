# Nova2.0

Une équipe d'agents IA (Python, [Mistral Agents SDK](https://docs.mistral.ai)) qui **prépare** le travail de génération de revenus sur quatre fronts :

| Sous-agent | Ce qu'il fait |
| --- | --- |
| `contenu-stratege` | Trouve des idées de contenu à fort potentiel (SEO, réseaux) et rédige des brouillons prêts à publier. |
| `prospection-scout` | Identifie des prospects qui correspondent à ton offre et rédige des messages de premier contact personnalisés. |
| `veille-marche` | Surveille prix, tendances et produits ; détecte des opportunités e-commerce ou d'arbitrage, chiffrées et sourcées. |
| `appels-offres-chasseur` | Repère des missions freelance et appels d'offres ouverts, et prépare les plans de réponse. |

Un agent coordinateur (`money-copilot`) route les demandes vers les spécialistes et compile un **brief quotidien** avec 3 actions prioritaires.

## Ce que l'agent ne fait PAS (par conception)

- Il **n'envoie rien à personne** : messages, candidatures et publications restent à valider par toi. L'agent prépare, tu exécutes.
- Il **ne promet aucun revenu** : aucun agent ne peut garantir de gagner de l'argent. Il produit des pistes, des estimations et des brouillons — leur valeur dépend de ton offre, de ta niche et de ton exécution.
- Il **n'achète rien et ne place rien** : pas de trading, pas d'achats automatiques.

## Structure

```
main.py                  Point d'entrée : expose `agent` pour le CLI
daily.py                 Lance la revue quotidienne complète
revenus/main.py          Coordinateur + prompt du brief quotidien
revenus/specialists.py   Les quatre spécialistes (sous-agents)
revenus/store.py         Outils de persistance : leads, opportunités, rapports (data/)
revenus/web.py           Outils web_search / web_fetch (httpx, garde SSRF)
tests/                   Tests sans clé API (modèle scripté)
```

Tout le travail des agents est tracé dans `data/` : `leads.json`, `opportunities.json`, `reports/*.md`.

## Installation

Prérequis : Python 3.12+, [uv](https://docs.astral.sh/uv/getting-started/installation/), une [clé d'API Mistral](https://console.mistral.ai/api-keys).

```bash
git clone <ce-dépôt> && cd money-maker-agents
uv sync
cp .env.example .env        # puis colle ta clé MISTRAL_API_KEY dans .env
```

## Utilisation

Chat interactif avec le coordinateur :

```bash
uv run --env-file .env agents chat
```

Revue quotidienne complète (les 4 spécialistes en parallèle + brief sauvegardé) :

```bash
uv run --env-file .env python daily.py "Je vends des formations Excel aux PME"
```

Depuis le chat, tu peux aussi demander une seule spécialité : « trouve-moi des prospects pour… », « veille sur les écouteurs sans fil », « missions freelance data analyst », « idées de contenu sur… ».

## Vérifications

```bash
uv run pytest -q      # 12 tests, sans clé API
uv run agents info    # affiche l'agent, ses outils et ses sous-agents
```

## Coûts et limites

- Chaque exécution consomme des appels modèles Mistral (facturés selon ton plan). La revue quotidienne lance 4 sous-agents : commence par une spécialité seule pour estimer le coût.
- La recherche web utilise l'endpoint HTML public de DuckDuckGo : sans clé payante, mais plus limité qu'une API de recherche dédiée. Pour plus de fiabilité, remplace-la par Tavily ou Brave (voir le cookbook « web-tools » du SDK).
- Les données (`data/`) restent en local ; rien n'est envoyé ailleurs que les appels modèle et les pages web consultées.
