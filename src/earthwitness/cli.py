import argparse
import asyncio
import os
import subprocess
import sys
from urllib.parse import quote, quote_plus

from . import intelligence, weather
from .game import Game, daily_city, today
from .guards import leaks


async def live_check() -> int:
    day = today()
    city = daily_city(day)
    game = Game(day=day, city=city)
    failed = False

    print(f"EarthWitness live check · {day.isoformat()}")
    print(f"Model: {intelligence.MODEL}")

    conditions = None

    try:
        conditions = await weather.get_weather(city)
        print("Open-Meteo: PASS")
        print(
            f"  {conditions.temperature_c}°C, "
            f"{conditions.conditions}, "
            f"humidity {conditions.humidity_percent}%, "
            f"wind {conditions.wind_kmh} km/h"
        )
    except weather.WeatherUnavailable:
        print("Open-Meteo: FAIL — check network and provider availability.")
        failed = True

    if not intelligence.api_key():
        print("Gemini: SKIPPED — GEMINI_API_KEY is not configured.")
        print("Offline geographic clues remain available.")
        return int(failed)

    try:
        if conditions is None:
            result = await intelligence.complete({
                "question_number": 1,
                "questions_total": 8,
                "weather": {},
                "unlocked_geography": [],
                "recent_conversation": [],
                "player_question": "Is current weather data available?",
                "retry": False,
            })
        else:
            result = await intelligence.answer(
                game,
                "Is it daylight, and how does the air feel?",
                conditions,
            )

        if not result or leaks(result, city):
            print("Gemini: FAIL — response did not pass the output guard.")
            failed = True
        else:
            print("Gemini: PASS")
            print(f"  Earth says: {result}")
    except (intelligence.MissingKey, intelligence.ModelUnavailable) as exc:
        cause = exc.__cause__ or exc
        detail = f"{type(cause).__name__}: {cause}"
        key = intelligence.api_key()
        if key:
            for secret in (key, quote(key, safe=""), quote_plus(key)):
                detail = detail.replace(secret, "[REDACTED]")
        print(f"Gemini: FAIL — {detail}")
        failed = True

    return int(failed)


def main() -> None:
    parser = argparse.ArgumentParser(prog="earthwitness")
    commands = parser.add_subparsers(dest="command", required=True)

    serve = commands.add_parser("serve", help="Start the game server.")
    serve.add_argument(
        "--host",
        default=os.getenv("EARTHWITNESS_HOST", "127.0.0.1"),
    )
    serve.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("EARTHWITNESS_PORT", "8000")),
    )

    commands.add_parser("run-all", help="Run all offline tests.")
    commands.add_parser("live-check", help="Check external services.")

    args = parser.parse_args()

    if args.command == "serve":
        import uvicorn

        uvicorn.run(
            "earthwitness.api:app",
            host=args.host,
            port=args.port,
            workers=1,
        )
    elif args.command == "run-all":
        result = subprocess.run(
            [sys.executable, "-m", "pytest"],
            check=False,
        )
        raise SystemExit(result.returncode)
    else:
        raise SystemExit(asyncio.run(live_check()))
