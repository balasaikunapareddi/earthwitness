import asyncio
import os
import subprocess
import sys
from types import SimpleNamespace

import httpx
import pytest

from earthwitness import intelligence, weather
from earthwitness.cities import CITIES
from earthwitness.cli import live_check
from earthwitness.game import EPOCH, Game
from earthwitness.schemas import Weather


def test_startup_removes_only_proxy_bypass_lists():
    proxies = {
        name: f"http://localhost:{port}"
        for port, name in enumerate(
            ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY",
             "all_proxy", "ALL_PROXY"), start=8001
        )
    }
    env = dict(os.environ, **proxies, no_proxy="bad:port", NO_PROXY="bad:port")
    subprocess.run(
        [
            sys.executable, "-c",
            "import os, earthwitness\n"
            "assert 'no_proxy' not in os.environ and 'NO_PROXY' not in os.environ\n"
            f"assert {proxies!r}.items() <= os.environ.items()",
        ],
        env=env,
        check=True,
    )


def payload():
    return {
        "current": {
            "time": "2026-12-27T14:15",
            "temperature_2m": 18.4,
            "relative_humidity_2m": 71,
            "wind_speed_10m": 16.8,
            "weather_code": 61,
            "is_day": 1,
        },
        "daily": {
            "sunrise": ["2026-12-27T07:12"],
            "sunset": ["2026-12-27T17:48"],
        },
    }


def conditions():
    return Weather(
        time="14:15",
        temperature_c=18.4,
        humidity_percent=71,
        wind_kmh=16.8,
        conditions="rain",
        is_day=True,
        sunrise="07:12",
        sunset="17:48",
    )


def test_weather_parsing():
    result = weather.parse_weather(payload())
    assert result == conditions()


def test_optional_daylight_fields():
    raw = payload()
    raw.pop("daily")
    raw["current"]["is_day"] = 0
    result = weather.parse_weather(raw)
    assert result.sunrise is None
    assert result.sunset is None
    assert result.is_day is False


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        (0, "clear sky"),
        (3, "overcast"),
        (45, "fog"),
        (55, "drizzle"),
        (63, "rain"),
        (75, "snow"),
        (82, "rain showers"),
        (95, "thunderstorm"),
        (99, "thunderstorm with hail"),
        (999, "conditions unavailable"),
    ],
)
def test_weather_codes(code, expected):
    assert weather.describe(code) == expected


def test_open_meteo_request(monkeypatch):
    seen = {}

    async def fake_get(self, url, params):
        seen["url"] = url
        seen["params"] = params
        return httpx.Response(
            200,
            json=payload(),
            request=httpx.Request("GET", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)
    result = asyncio.run(weather.fetch_weather(CITIES[0]))

    assert result.temperature_c == 18.4
    assert seen["url"] == weather.URL
    assert seen["params"]["latitude"] == CITIES[0].lat
    assert seen["params"]["longitude"] == CITIES[0].lon
    assert seen["params"]["timezone"] == "auto"
    assert "is_day" in seen["params"]["current"]


def test_weather_http_failure(monkeypatch):
    async def fake_get(self, url, params):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx.AsyncClient, "get", fake_get)

    with pytest.raises(weather.WeatherUnavailable):
        asyncio.run(weather.fetch_weather(CITIES[0]))


def test_weather_cache(monkeypatch):
    calls = []
    weather._cache.clear()

    async def fake_fetch(city):
        calls.append(city)
        return conditions()

    monkeypatch.setattr(weather, "fetch_weather", fake_fetch)

    async def exercise():
        first = await weather.get_weather(CITIES[0])
        second = await weather.get_weather(CITIES[0])
        assert first == second
        assert len(calls) == 1

        key = (CITIES[0].lat, CITIES[0].lon)
        weather._cache[key] = (0.0, first)
        monkeypatch.setattr(weather, "CACHE_SECONDS", 0)
        await weather.get_weather(CITIES[0])
        assert len(calls) == 2

    asyncio.run(exercise())
    weather._cache.clear()


def test_prompt_is_packaged():
    prompt = intelligence.system_prompt()
    assert "You are Earth" in prompt
    assert "unlocked_geography" in prompt


def test_missing_key_does_not_call_model(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(intelligence.MissingKey):
        asyncio.run(intelligence.complete({}))


def test_litellm_wiring(monkeypatch):
    seen = {}

    async def fake_completion(**kwargs):
        seen.update(kwargs)
        message = SimpleNamespace(content="My air is cool.")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setenv("GEMINI_API_KEY", "offline-key")
    monkeypatch.setitem(
        sys.modules,
        "litellm",
        SimpleNamespace(acompletion=fake_completion),
    )

    result = asyncio.run(intelligence.complete({"player_question": "Weather?"}))

    assert result == "My air is cool."
    assert seen["model"] == "gemini/gemini-3.5-flash-lite"
    assert seen["api_key"] == "offline-key"
    assert seen["messages"][0]["role"] == "system"
    assert seen["messages"][1]["role"] == "user"
    assert seen["num_retries"] == 0
    assert seen["drop_params"] is True


def test_empty_model_response(monkeypatch):
    async def fake_completion(**kwargs):
        message = SimpleNamespace(content="")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setenv("GEMINI_API_KEY", "offline-key")
    monkeypatch.setitem(
        sys.modules,
        "litellm",
        SimpleNamespace(acompletion=fake_completion),
    )

    with pytest.raises(intelligence.ModelUnavailable):
        asyncio.run(intelligence.complete({}))


def test_model_context_excludes_secret_identifiers(monkeypatch):
    captured = {}
    city = next(city for city in CITIES if city.name == "Tokyo")
    game = Game(day=EPOCH, city=city)

    async def fake_complete(data):
        captured.update(data)
        return "My air is mild."

    monkeypatch.setattr(intelligence, "complete", fake_complete)

    result = asyncio.run(
        intelligence.answer(game, "How does the air feel?", conditions())
    )

    assert result == "My air is mild."
    assert "Tokyo" not in str(captured)
    assert "Japan" not in str(captured)
    assert str(city.lat) not in str(captured)
    assert str(city.lon) not in str(captured)
    assert captured["weather"]["temperature_c"] == 18.4
    assert captured["question_number"] == 1
    assert city.landmark not in captured["unlocked_geography"]


def test_live_check_without_key(monkeypatch, capsys):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    async def fake_weather(city):
        return conditions()

    monkeypatch.setattr(weather, "get_weather", fake_weather)
    assert asyncio.run(live_check()) == 0

    output = capsys.readouterr().out
    assert "Open-Meteo: PASS" in output
    assert "Gemini: SKIPPED" in output


def test_live_check_with_key(monkeypatch, capsys):
    monkeypatch.setenv("GEMINI_API_KEY", "offline-key")

    async def fake_weather(city):
        return conditions()

    async def fake_complete(data):
        return "My skies are cloudy."

    monkeypatch.setattr(weather, "get_weather", fake_weather)
    monkeypatch.setattr(intelligence, "complete", fake_complete)

    assert asyncio.run(live_check()) == 0
    output = capsys.readouterr().out
    assert "Open-Meteo: PASS" in output
    assert "Gemini: PASS" in output


def test_live_check_reports_provider_error_without_key_material(monkeypatch, capsys):
    key = "offline/key+secret"
    monkeypatch.setenv("GEMINI_API_KEY", key)

    async def fake_weather(city):
        return conditions()

    async def fail(**kwargs):
        raise ValueError(
            f"Unsupported temperature for {kwargs['api_key']} "
            "at /generate?key=offline%2Fkey%2Bsecret"
        )

    monkeypatch.setattr(weather, "get_weather", fake_weather)
    monkeypatch.setitem(sys.modules, "litellm", SimpleNamespace(acompletion=fail))
    assert asyncio.run(live_check()) == 1
    captured = capsys.readouterr()
    assert "Gemini: FAIL — ValueError: Unsupported temperature" in captured.out
    assert captured.out.count("[REDACTED]") == 2
    assert "secret" not in captured.out + captured.err


def test_live_check_failure(monkeypatch, capsys):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    async def fail(city):
        raise weather.WeatherUnavailable()

    monkeypatch.setattr(weather, "get_weather", fail)
    assert asyncio.run(live_check()) == 1
    assert "Open-Meteo: FAIL" in capsys.readouterr().out
