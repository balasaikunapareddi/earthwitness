import json
import os
from pathlib import Path

from .game import Game, unlocked_clues
from .guards import SAFE_FALLBACK, leaks
from .schemas import Weather


MODEL = "gemini/gemini-3.5-flash-lite"
PROMPT_PATH = Path(__file__).parent / "prompts" / "earth.txt"


class MissingKey(Exception):
    pass


class ModelUnavailable(Exception):
    pass


def api_key() -> str:
    return os.getenv("GEMINI_API_KEY", "").strip()


def system_prompt() -> str:
    return PROMPT_PATH.read_text(encoding="utf-8")


async def complete(payload: dict) -> str:
    key = api_key()
    if not key:
        raise MissingKey("GEMINI_API_KEY is not configured.")

    try:
        from litellm import acompletion

        response = await acompletion(
            model=MODEL,
            api_key=key,
            messages=[
                {"role": "system", "content": system_prompt()},
                {
                    "role": "user",
                    "content": json.dumps(payload, ensure_ascii=False),
                },
            ],
            temperature=0.55,
            drop_params=True,
            max_tokens=350,
            timeout=30,
            num_retries=0,
        )
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Empty model response.")
        return content.strip()
    except Exception as exc:
        raise ModelUnavailable("Gemini could not answer.") from exc


async def answer(game: Game, question: str, weather: Weather) -> str:
    payload = {
        "question_number": game.used + 1,
        "questions_total": 8,
        "weather": weather.model_dump(),
        "unlocked_geography": unlocked_clues(game.city, game.used + 1),
        "recent_conversation": [
            {"question": turn.question, "answer": turn.answer}
            for turn in game.history[-3:]
        ],
        "player_question": question,
        "retry": False,
    }

    for attempt in range(2):
        payload["retry"] = bool(attempt)
        result = await complete(payload)
        if not leaks(result, game.city):
            return result

    if not leaks(SAFE_FALLBACK, game.city):
        return SAFE_FALLBACK
    return "My clouds keep that secret."
