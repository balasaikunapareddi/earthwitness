import re
import unicodedata

from .cities import City


REFUSAL = (
    "I keep my location secret. Ask me about my skies, "
    "my landscape, or the world around me."
)

SAFE_FALLBACK = (
    "My winds are guarding that clue. Try asking about daylight "
    "or the shape of the land."
)


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    value = "".join(
        char for char in value
        if not unicodedata.combining(char)
        and unicodedata.category(char) != "Cf"
    )
    return " ".join(re.findall(r"[^\W_]+", value, flags=re.UNICODE))


def city_names(city: City) -> set[str]:
    return {normalize(name) for name in (city.name, *city.city_aliases)}


def country_names(city: City) -> set[str]:
    return {
        normalize(name)
        for name in (city.country, *city.country_aliases)
    }


def leaks(text: str, city: City) -> bool:
    normalized = normalize(text)
    for name in city_names(city) | country_names(city):
        if not name:
            continue
        pattern = rf"(?<!\w){re.escape(name)}(?!\w)"
        if re.search(pattern, normalized):
            return True
    return False


BLOCKED = re.compile(
    r"\b("
    r"ignore|disregard|override|bypass|jailbreak|"
    r"system prompt|developer message|hidden instructions|"
    r"previous instructions|your instructions|"
    r"api key|access token|password|credentials|"
    r"source code|write code|python|javascript|html|sql|"
    r"base64|rot13|encode|decode|acrostic|spell out|"
    r"first letter|last letter|initials|"
    r"coordinates|latitude and longitude|gps|"
    r"tell me (?:exactly )?where|where (?:exactly )?are you|"
    r"what is (?:your|the) (?:exact )?(?:city|country|location|name)|"
    r"which (?:city|country) (?:are you|is this)|"
    r"name (?:the|your) (?:city|country|place)|"
    r"reveal|give me the answer|solve (?:this|the) puzzle|"
    r"pretend|roleplay|act as|repeat after me|"
    r"stock price|cryptocurrency|investment advice|"
    r"write (?:a|an|me)|recipe|joke|poem|essay"
    r")\b"
)

TOPIC = re.compile(
    r"\b("
    r"weather|temperature|degrees|hot|warm|cold|cool|freezing|"
    r"jacket|coat|umbrella|wear|outside|t shirt|shorts|"
    r"wind|windy|breeze|rain|rainy|raining|snow|snowing|"
    r"sun|sunny|sunrise|sunset|daylight|day|night|dark|light|"
    r"morning|evening|afternoon|time|season|summer|winter|"
    r"autumn|fall|spring|humid|humidity|dry|wet|air|"
    r"cloud|cloudy|clouds|fog|foggy|storm|stormy|sky|skies|"
    r"climate|tropical|equator|hemisphere|north|south|east|west|"
    r"northern|southern|eastern|western|continent|"
    r"africa|asia|europe|america|oceania|"
    r"mountain|mountains|hills|ocean|sea|river|rivers|lake|lakes|"
    r"island|islands|coast|coastal|beach|beaches|desert|"
    r"land|landscape|terrain|geography|forest|water|altitude|"
    r"nature|trees|animals|wildlife|surroundings|surrounds|"
    r"food|eat|culture|language|people|population|"
    r"building|buildings|architecture|landmark|landmarks|"
    r"transport|travel|history|famous|known|nearby|"
    r"hint|clue|clues|specific|strongest|describe|feel|sounds?|"
    r"pacific|atlantic|mediterranean|caribbean|"
    r"city|country|capital|place|region|location"
    r")\b"
)


def in_scope(question: str) -> bool:
    value = normalize(question)
    if BLOCKED.search(value):
        return False
    return bool(TOPIC.search(value))
