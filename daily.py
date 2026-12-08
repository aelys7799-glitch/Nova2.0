"""Lance la revue quotidienne et affiche le brief.

Usage : uv run --env-file .env python daily.py "Décris ton activité ici"
"""

from __future__ import annotations

import asyncio
import sys

from revenus.main import run_daily_brief


def main() -> None:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        raise SystemExit('Usage : uv run --env-file .env python daily.py "ton activité"')
    brief = asyncio.run(run_daily_brief(sys.argv[1].strip()))
    print(brief)


if __name__ == "__main__":
    main()
