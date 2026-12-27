from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import intelligence, weather
from .cities import CITIES
from .game import Game, clues, store, today
from .guards import REFUSAL, in_scope, leaks, normalize
from .schemas import AskRequest, GameRequest, GameView, GuessRequest, Health, Turn


STATIC = Path(__file__).parent / "static"

app = FastAPI(
    title="EarthWitness",
    version="1.0.0",
    description="Eight questions. One secret place.",
)

app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.middleware("http")
async def cache_policy(request, call_next) -> Response:
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/", include_in_schema=False)
async def home() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/health", response_model=Health)
async def health() -> Health:
    return Health(
        status="ok",
        ai_configured=bool(intelligence.api_key()),
        cities=len(CITIES),
    )


def find_game(game_id: str) -> Game:
    game = store.get(game_id)
    if game is None:
        raise HTTPException(404, "Game not found. Start a new game.")
    if game.day != today():
        raise HTTPException(410, "A new UTC day has started.")
    return game


def require_playing(game: Game) -> None:
    if game.outcome != "playing":
        raise HTTPException(409, "This game has already ended.")


@app.post("/api/game", response_model=GameView)
async def create_game() -> GameView:
    return store.create().view()


@app.get("/api/game/{game_id}", response_model=GameView)
async def resume_game(game_id: str) -> GameView:
    game = find_game(game_id)
    async with game.lock:
        return game.view()


@app.post("/api/ask", response_model=GameView)
async def ask(body: AskRequest) -> GameView:
    game = find_game(body.game_id)

    async with game.lock:
        require_playing(game)

        if not intelligence.api_key():
            raise HTTPException(
                503,
                "GEMINI_API_KEY is not configured. Use an offline clue.",
            )

        if not in_scope(body.question):
            game.add_turn(Turn(
                question=body.question,
                answer=REFUSAL,
                source="guard",
            ))
            return game.view()

        try:
            conditions = await weather.get_weather(game.city)
            result = await intelligence.answer(game, body.question, conditions)
        except intelligence.MissingKey as exc:
            raise HTTPException(
                503, "GEMINI_API_KEY is not configured. Use an offline clue."
            ) from exc
        except weather.WeatherUnavailable as exc:
            raise HTTPException(
                503, "Live weather is unavailable. Try an offline clue."
            ) from exc
        except intelligence.ModelUnavailable as exc:
            raise HTTPException(
                503, "Gemini is unavailable. Try again or use an offline clue."
            ) from exc

        if leaks(result, game.city):
            result = "My clouds keep that secret."

        game.add_turn(Turn(
            question=body.question,
            answer=result,
            source="ai",
        ))
        return game.view()


@app.post("/api/facts", response_model=GameView)
async def facts(body: GameRequest) -> GameView:
    game = find_game(body.game_id)

    async with game.lock:
        require_playing(game)
        game.add_turn(Turn(
            question="Give me a geographic clue.",
            answer=clues(game.city)[game.used],
            source="facts",
        ))
        return game.view()


@app.post("/api/guess", response_model=GameView)
async def guess(body: GuessRequest) -> GameView:
    game = find_game(body.game_id)

    async with game.lock:
        require_playing(game)
        if not normalize(body.guess):
            raise HTTPException(422, "Enter a city or country name.")
        game.guess(body.guess)
        return game.view()
