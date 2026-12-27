from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class GameRequest(RequestModel):
    game_id: str = Field(min_length=1, max_length=100)


class AskRequest(GameRequest):
    question: str = Field(min_length=1, max_length=300)


class GuessRequest(GameRequest):
    guess: str = Field(min_length=1, max_length=120)


class Turn(BaseModel):
    question: str
    answer: str
    source: Literal["ai", "facts", "guard"]


class Reveal(BaseModel):
    city: str
    country: str
    lat: float
    lon: float


Outcome = Literal["playing", "city", "country", "wrong", "exhausted"]


class GameView(BaseModel):
    game_id: str
    day: date
    questions_used: int
    questions_remaining: int
    max_questions: int
    history: list[Turn]
    outcome: Outcome
    score: int | None = None
    share: str | None = None
    reveal: Reveal | None = None


class Health(BaseModel):
    status: Literal["ok"]
    ai_configured: bool
    cities: int


class Weather(BaseModel):
    time: str
    temperature_c: float
    humidity_percent: int
    wind_kmh: float
    conditions: str
    is_day: bool
    sunrise: str | None = None
    sunset: str | None = None
