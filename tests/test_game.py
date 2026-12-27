from datetime import date, timedelta

import pytest

from earthwitness.cities import CITIES
from earthwitness.game import (
    EPOCH,
    MAX_QUESTIONS,
    Game,
    calculate_score,
    classify_guess,
    clues,
    daily_city,
    unlocked_clues,
)
from earthwitness.guards import leaks
from earthwitness.schemas import Turn


def city_named(name):
    return next(city for city in CITIES if city.name == name)


def test_catalog():
    assert len(CITIES) == 60
    assert len({city.name for city in CITIES}) == 60
    assert len({city.country for city in CITIES}) >= 35

    for city in CITIES:
        assert -90 <= city.lat <= 90
        assert -180 <= city.lon <= 180
        assert city.country
        assert city.landscape
        assert city.culture
        assert city.landmark


def test_daily_determinism():
    day = date(2026, 12, 27)
    first = daily_city(day)
    assert all(daily_city(day) == first for _ in range(100))


@pytest.mark.parametrize("block", [-2, -1, 0, 1, 2, 15])
def test_complete_rotation(block):
    start = EPOCH + timedelta(days=block * len(CITIES))
    selected = [
        daily_city(start + timedelta(days=i))
        for i in range(len(CITIES))
    ]
    assert set(selected) == set(CITIES)


def test_no_adjacent_repeats():
    for i in range(-180, 720):
        day = EPOCH + timedelta(days=i)
        assert daily_city(day) != daily_city(day + timedelta(days=1))


def test_all_clues_are_safe():
    for city in CITIES:
        facts = clues(city)
        assert len(facts) == MAX_QUESTIONS
        for fact in facts:
            assert fact
            assert not leaks(fact, city)


def test_clues_escalate():
    city = city_named("Paris")
    assert len(unlocked_clues(city, 1)) == 2
    assert city.landmark not in unlocked_clues(city, 4)
    assert city.culture in unlocked_clues(city, 6)
    assert city.landmark in unlocked_clues(city, 7)


@pytest.mark.parametrize(
    ("guess", "expected"),
    [
        ("Tokyo", "city"),
        ("  tOkYo  ", "city"),
        ("TOKYO, JAPAN", "city"),
        ("Tokyo Japan", "city"),
        ("Japan", "country"),
        ("Osaka, Japan", "country"),
        ("Kyoto", "wrong"),
        ("Lisbon, Portugal", "wrong"),
        ("", "wrong"),
    ],
)
def test_guess_classification(guess, expected):
    assert classify_guess(city_named("Tokyo"), guess) == expected


def test_accents_and_aliases():
    assert classify_guess(city_named("São Paulo"), "Sao PAULO") == "city"
    assert classify_guess(city_named("New York"), " nyc ") == "city"
    assert classify_guess(city_named("New York"), "USA") == "country"
    assert classify_guess(city_named("New Delhi"), "Delhi") == "city"
    assert classify_guess(city_named("New York"), "New   York") == "city"


def test_city_country_same_name():
    assert classify_guess(city_named("Singapore"), "Singapore") == "city"


@pytest.mark.parametrize(
    ("outcome", "used", "expected"),
    [
        ("city", 0, 1000),
        ("city", 3, 700),
        ("city", 7, 300),
        ("country", 0, 250),
        ("country", 4, 150),
        ("wrong", 2, 0),
        ("exhausted", 8, 0),
    ],
)
def test_score(outcome, used, expected):
    assert calculate_score(outcome, used) == expected


def test_game_hides_secret_before_end():
    game = Game(day=EPOCH, city=city_named("Tokyo"))
    view = game.view()
    assert view.reveal is None
    assert view.score is None
    assert view.share is None
    assert "Tokyo" not in view.model_dump_json()


def test_game_completion_and_share():
    game = Game(day=EPOCH, city=city_named("Tokyo"))

    for _ in range(3):
        game.add_turn(Turn(question="Weather?", answer="Cool.", source="ai"))

    game.guess("Tokyo")
    result = game.view()

    assert result.score == 700
    assert result.outcome == "city"
    assert result.reveal.city == "Tokyo"
    assert "Tokyo" not in result.share
    assert "Japan" not in result.share
    assert "🟦🟦🟦🟩" in result.share
    assert "3/8" in result.share

    with pytest.raises(ValueError):
        game.guess("Tokyo")


def test_eighth_turn_ends_game():
    game = Game(day=EPOCH, city=CITIES[0])

    for _ in range(8):
        game.add_turn(Turn(question="Hint?", answer="A clue.", source="facts"))

    result = game.view()
    assert result.outcome == "exhausted"
    assert result.questions_remaining == 0
    assert result.reveal is not None
    assert result.score == 0

    with pytest.raises(ValueError):
        game.add_turn(Turn(question="Again?", answer="No.", source="ai"))
