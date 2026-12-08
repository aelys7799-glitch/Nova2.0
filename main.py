"""Point d'entrée du projet : expose `agent` pour le CLI (`uv run agents chat`)."""

from revenus.main import DAILY_BRIEF_PROMPT, agent, run_daily_brief

__all__ = ["DAILY_BRIEF_PROMPT", "agent", "run_daily_brief"]


if __name__ == "__main__":
    import asyncio

    activity = input("Décris ton activité (offre, niche, profil) : ").strip()
    if not activity:
        raise SystemExit("Une description d'activité est requise.")
    print(asyncio.run(run_daily_brief(activity)))
