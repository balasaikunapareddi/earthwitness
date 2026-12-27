import asyncio
import hashlib
import random
import secrets
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from functools import lru_cache

from .cities import CITIES, City
from .guards import city_names, country_names, leaks, normalize
from .schemas import GameView, Outcome, Reveal, Turn


MAX_QUESTIONS = 8
EPOCH = date(2026, 1, 1)


def today() -> date:
    return datetime.now(timezone.utc).date()


def _shuffled(block: int) -> list[City]:
    seed = hashlib.sha256(f"EarthWitness:v1:{block}".encode()).digest()
    result = list(CITIES)
    random.Random(int.from_bytes(seed, "big")).shuffle(result)
    return result


@lru_cache(maxsize=32)
def rotation(block: int) -> tuple[City, ...]:
    result = _shuffled(block)
    previous_last = _shuffled(block - 1)[-1]
    if result[0] == previous_last:
        result[0], result[1] = result[1], result[0]
    return tuple(result)


def daily_city(day: date) -> City:
    block, index = divmod((day - EPOCH).days, len(CITIES))
    return rotation(block)[index]


def clues(city: City) -> list[str]:
    vertical = "north" if city.lat >= 0 else "south"
    horizontal = "east" if city.lon >= 0 else "west"

    if abs(city.lat) < 23.44:
        zone = "I lie within the tropical latitudes."
    elif abs(city.lat) < 50:
        zone = "I lie in the middle latitudes."
    else:
        zone = "I lie at a relatively high latitude."

    candidates = [
        f"I am {vertical} of the equator.",
        zone,
        f"I lie {horizontal} of the prime meridian.",
        f"My part of the world is {city.continent}.",
        city.landscape,
        city.culture,
        city.landmark,
        f"Think of {city.continent}. {city.landscape} {city.landmark}",
    ]
    return [
        clue if not leaks(clue, city)
        else "My landscape holds another secret. Try a different clue."
        for clue in candidates
    ]


def unlocked_clues(city: City, number: int) -> list[str]:
    facts = clues(city)
    if number <= 2:
        return facts[:2]
    if number <= 4:
        return facts[:5]
    if number <= 6:
        return facts[:6]
    return facts[:7]


def classify_guess(city: City, raw: str) -> Outcome:
    parts = [normalize(part) for part in raw.split(",") if normalize(part)]
    if not parts:
        return "wrong"

    cities = city_names(city)
    countries = country_names(city)

    if parts[0] in cities:
        return "city"
    if len(parts) == 1:
        if parts[0] in countries:
            return "country"
        for name in cities:
            for country in countries:
                if parts[0] == f"{name} {country}":
                    return "city"
    elif parts[-1] in countries:
        return "country"

    return "wrong"


def calculate_score(outcome: Outcome, used: int) -> int:
    if outcome == "city":
        return max(0, 1000 - used * 100)
    if outcome == "country":
        return max(0, 250 - used * 25)
    return 0


@dataclass(slots=True)
class Game:
    day: date
    city: City
    game_id: str = field(default_factory=lambda: secrets.token_urlsafe(24))
    history: list[Turn] = field(default_factory=list)
    outcome: Outcome = "playing"
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)

    @property
    def used(self) -> int:
        return len(self.history)

    def add_turn(self, turn: Turn) -> None:
        if self.outcome != "playing" or self.used >= MAX_QUESTIONS:
            raise ValueError("Game already finished.")
        self.history.append(turn)
        if self.used == MAX_QUESTIONS:
            self.outcome = "exhausted"

    def guess(self, value: str) -> None:
        if self.outcome != "playing":
            raise ValueError("Game already finished.")
        self.outcome = classify_guess(self.city, value)

    def share_text(self) -> str:
        labels = {
            "city": "City solved",
            "country": "Country found",
            "wrong": "Missed today",
            "exhausted": "Out of questions",
        }
        symbols = {
            "city": "🟩",
            "country": "🟨",
            "wrong": "🟥",
            "exhausted": "",
        }
        cells = "🟦" * self.used + symbols.get(self.outcome, "")
        cells += "⬜" * max(0, MAX_QUESTIONS - len(cells))
        score = calculate_score(self.outcome, self.used)
        return (
            f"🌍 EarthWitness {self.day.isoformat()}\n"
            f"{cells}\n"
            f"{labels[self.outcome]} · {self.used}/{MAX_QUESTIONS}"
            f" questions · {score} points"
        )

    def view(self) -> GameView:
        finished = self.outcome != "playing"
        return GameView(
            game_id=self.game_id,
            day=self.day,
            questions_used=self.used,
            questions_remaining=MAX_QUESTIONS - self.used,
            max_questions=MAX_QUESTIONS,
            history=self.history,
            outcome=self.outcome,
            score=calculate_score(self.outcome, self.used) if finished else None,
            share=self.share_text() if finished else None,
            reveal=Reveal(
                city=self.city.name,
                country=self.city.country,
                lat=self.city.lat,
                lon=self.city.lon,
            ) if finished else None,
        )


class GameStore:
    def __init__(self) -> None:
        self.games: dict[str, Game] = {}

    def create(self) -> Game:
        day = today()
        expired = [key for key, game in self.games.items() if game.day != day]
        for key in expired:
            self.games.pop(key, None)

        game = Game(day=day, city=daily_city(day))
        self.games[game.game_id] = game
        return game

    def get(self, game_id: str) -> Game | None:
        return self.games.get(game_id)


store = GameStore()
