<div align="center">

🌎　·　🌍　·　🌏

<h1>EarthWitness</h1>

<strong>Earth knows where it is. Can you get it to talk?</strong>

<p>One secret city each UTC day · Eight questions · One final guess</p>

<kbd>Python 3.11+</kbd> <kbd>FastAPI</kbd> <kbd>60 cities</kbd> <kbd>Offline clues</kbd> <kbd>Vanilla JS</kbd> <kbd>111 offline test cases</kbd>

<p><a href="#play">Try a puzzle ↓</a> · <a href="#start">Run locally</a> · <a href="#architecture">See how it works</a></p>

</div>

A photo gives away the skyline. A map gives away the coast. Here you have to **choose what to ask**.

“Would I need a jacket?” might tell you the temperature and the wind. “Is the sun up?” might eliminate half your shortlist. Now you're torn between two cities. Is one more clue worth 100 points?

With a Gemini key, Earth answers in the first person using current weather and progressively unlocked geography. Without one, you can play the same daily city through a sequence of offline clues.

<a id="play"></a>
## 🧭 Play a round right here

**February 9, 2026 · Offline replay** — a past puzzle from the game engine. Stop as soon as you have a city in mind.

> **You**　Give me a geographic clue.  
> **Earth**　I am south of the equator.

<details>
<summary>🟦🟦　Clue 2 · 800 city points left</summary>

I lie in the middle latitudes.

</details>

<details>
<summary>🟦🟦🟦　Clue 3 · 700 city points left</summary>

I lie east of the prime meridian.

</details>

<details>
<summary>🟦🟦🟦🟦　Clue 4 · 600 city points left</summary>

My part of the world is Africa.

</details>

<details>
<summary>🟦🟦🟦🟦🟦　Clue 5 · 500 city points left</summary>

A mountainous peninsula reaches into the southern Atlantic.

</details>

<details>
<summary>🟩　Made your guess? Reveal the city and share card</summary>

**Cape Town, South Africa.** The fifth clue ties the mountainous peninsula to the southern Atlantic.

Here's what **Copy result** produces for a city solve after five questions. Your friends can see how quickly you got there without seeing the answer.

```text
🌍 EarthWitness 2026-02-09
🟦🟦🟦🟦🟦🟩⬜⬜
City solved · 5/8 questions · 500 points
```

</details>

---

**Explore**　[How to play](#rules) · [Demo](#demo) · [Features](#features) · [Quickstart](#start) · [Configuration](#config) · [CLI](#cli)  
**Build**　[Architecture](#architecture) · [API](#api) · [Testing](#testing) · [Project tree](#tree) · [Contributing](#contribute)  
**More**　[Roadmap](#roadmap) · [FAQ](#faq) · [Limits](#limits) · [License](#license)

<a id="rules"></a>
## 🎮 How to play

| ① Ask | ② Narrow it down | ③ Commit | ④ Share |
| :--- | :--- | :--- | :--- |
| Type a question or tap **Offline clue**. | Compare conditions with the landscape. | Enter a city, country, or `City, Country`. | Watch the globe reveal the location and copy your score. |

> [!IMPORTANT]
> **Guess before asking question eight.** The eighth answer triggers the reveal and scores zero. A final guess also ends the round, even if it's wrong.

| Result | Score after *q* questions | After 3 |
| :--- | :--- | ---: |
| 🟩 Correct city | 1,000 − 100 × *q* | 700 |
| 🟨 Correct country alone or with a wrong city | 250 − 25 × *q* | 175 |
| 🟥 Wrong guess or no guess by the reveal | 0 | 0 |

**Try this opening in AI mode** *(illustrative dialogue, not a live weather report)*

> **You**　Would I need a jacket outside?  
> **Earth**　My air is 12°C, and a 24 km/h wind is coming through. I'd bring one.  
> **You**　Are you north of the equator?  
> **Earth**　No. I'm on the southern side.

A cool afternoon could fit dozens of cities. Ask about the coastline next, or spend a turn on a geographic clue. Both modes use the same counter. A scope refusal costs a turn. A service error doesn't.

<a id="demo"></a>
## 🎬 Demo

**Recording placeholder** · The playable replay above stands in until a GIF is recorded.

<!-- ![EarthWitness gameplay from first clue to globe reveal and score](docs/demo.gif) -->

<details>
<summary>Record the demo and enable the preview</summary>

1. Run the app locally. Open a fresh browser session at 1280 × 800 and hide personal tabs and notifications.
2. In ScreenToGif or Kap, capture the globe and chat together at 12 fps. Aim for 15–20 seconds.
3. Show the spinning globe, ask “Is it daylight?”, then take an **Offline clue**. Pause on the counter. Submit a final guess, capture the reveal, and finish on **Copy result**. Without a key, use two offline clues instead.
4. Trim waits, resize to about 960 px wide, and export to `docs/demo.gif`. Wait until that UTC puzzle has expired before posting the reveal.
5. Commit the GIF and remove the HTML comment markers around this exact line above the disclosure:

```markdown
![EarthWitness gameplay from first clue to globe reveal and score](docs/demo.gif)
```

</details>

<a id="features"></a>
## ✨ Features

| What you get | How it works |
| :--- | :--- |
| A shared daily puzzle | A seeded shuffle uses every city once per 60-day block and avoids back-to-back repeats across blocks. |
| A sky that changes | Open-Meteo supplies temperature, humidity, wind, conditions, daylight, and local sunrise and sunset when available. |
| A conversation with Earth | Gemini receives the question, weather, unlocked clues, and up to three recent turns. |
| Two ways to play | Switch between natural-language questions and fixed clues mid-round when AI is configured. |
| A spoiler check | A normalized city, country, or alias match triggers one retry. A second match gets a safe fallback. |
| A reveal worth sharing | A Canvas globe centers on the answer. The copied emoji grid leaves the location out. |

<a id="start"></a>
## 🚀 Quickstart

**Python 3.11+** is all you need to start the install. The UI ships with the server. No frontend build or API key is required for offline clues.

From a checkout or extracted ZIP, open the directory containing `pyproject.toml`. To clone instead, copy the repository URL from GitHub's **Code** menu and run `git clone <copied-url> EarthWitness`, then `cd EarthWitness`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
earthwitness serve
```

On Windows PowerShell, replace the activation line with `.venv\Scripts\Activate.ps1`.

Open **[localhost:8000](http://127.0.0.1:8000/)** and select **Offline clue**. For natural-language questions, stop the server, set the key in the same shell, and restart.

<a id="config"></a>
## 🔑 Configuration

| Environment variable | Default | Effect |
| :--- | :--- | :--- |
| `GEMINI_API_KEY` | Unset | Enables AI questions through LiteLLM using `gemini/gemini-3.5-flash-lite`. |
| `EARTHWITNESS_HOST` | `127.0.0.1` | Server bind address. |
| `EARTHWITNESS_PORT` | `8000` | Server port. |

```bash
# Bash — read the key without putting it in shell history
read -rs -p "Gemini API key: " GEMINI_API_KEY
export GEMINI_API_KEY
earthwitness serve
```

PowerShell users can set `$env:GEMINI_API_KEY` before launching. The process reads environment variables directly. [`.env.example`](.env.example) documents the names, and the app does **not** load a local `.env` automatically.

**Without a key**, the UI disables AI input. For an active game, `POST /api/ask` returns HTTP **503** without spending a turn. `POST /api/facts` needs neither a key nor network access on the server.

<a id="cli"></a>
## ⌨️ CLI

| Command | Behavior |
| :--- | :--- |
| `earthwitness serve` | Starts Uvicorn with one worker. Override defaults with `--host` and `--port`. |
| `earthwitness run-all` | Runs `python -m pytest` in the current directory and returns its exit code. |
| `earthwitness live-check` | Calls Open-Meteo and checks Gemini if configured. Missing key prints `SKIPPED`. A failed check returns a nonzero exit code. |

You can also use `python -m earthwitness serve`. The live check can consume model quota and print clues about today's puzzle.

<a id="architecture"></a>
## 🛰️ Architecture

**Python chooses the place, counts the turns, and scores the guess. Gemini writes Earth's dialogue.**

```mermaid
flowchart TD
    UI["Static HTML, JS and Canvas"] <-->|"HTTP"| API["FastAPI · api.py"]
    API -->|"New game"| Pick["UTC daily pick · game.py + cities.py"]
    Pick --> State["In-memory Game · game.py"]
    API -->|"Offline clue or guess"| State
    API -->|"Question with key"| Scope{"In scope? · guards.py"}
    Scope -->|"No · refusal"| State
    Scope -->|"Yes"| Weather["weather.py · 10-minute cache"]
    Weather <-->|"Cache miss"| Meteo["Open-Meteo"]
    Weather --> AI["intelligence.py · LiteLLM + Gemini"]
    State -->|"Unlocked clues and history"| AI
    Prompt["prompts/earth.txt"] --> AI
    AI --> Guard{"Name detected? · guards.py"}
    Guard -->|"First match · retry once"| AI
    Guard -->|"Clear answer or safe fallback"| State
    State -->|"GameView · schemas.py"| API
```

<details>
<summary>What does the model know on each turn?</summary>

| AI turn | Geographic context available |
| :--- | :--- |
| 1–2 | North or south of the equator and latitude band |
| 3–4 | Also east or west of the prime meridian, continent, and landscape |
| 5–6 | Also a cultural clue |
| 7–8 | Also a landmark description |

The server omits explicit location fields from the model payload. Player text can still contain place names. The [system prompt](src/earthwitness/prompts/earth.txt) asks Gemini to avoid confirming guesses. [Output checks](src/earthwitness/guards.py) run separately.

Offline clues use the current turn index directly. For example, after four AI questions, **Offline clue** returns the fifth clue, the landscape.

</details>

<a id="api"></a>
## 🔌 API

Open the local [interactive API docs](http://127.0.0.1:8000/docs) to try a round. Send POST fields as JSON.

| Method | Path | Request | Response |
| :--- | :--- | :--- | :--- |
| GET | `/` | None | Game HTML with assets under `/static` |
| GET | `/health` | None | `status`, `ai_configured`, `cities` |
| POST | `/api/game` | No body required | New `GameView` with an opaque `game_id` |
| GET | `/api/game/{game_id}` | ID in path | Current `GameView` |
| POST | `/api/ask` | `game_id`, `question` (1–300 characters) | `GameView` with an AI answer or refusal |
| POST | `/api/facts` | `game_id` | `GameView` with one offline clue |
| POST | `/api/guess` | `game_id`, `guess` (1–120 characters) | Final `GameView` with score, share text, and reveal |

[GameView](src/earthwitness/schemas.py) includes the UTC day, turn counts, history, and outcome. During play, `score`, `share`, and `reveal` are null. The final reveal contains city, country, latitude, and longitude.

<details>
<summary>Try a two-request offline round in Bash</summary>

With the server running, open another terminal in the activated environment.

```bash
base=http://127.0.0.1:8000
id=$(curl -fsS -X POST "$base/api/game" | python -c 'import json,sys; print(json.load(sys.stdin)["game_id"])')
curl -fsS -H 'Content-Type: application/json' \
  -d "{\"game_id\":\"$id\"}" "$base/api/facts" | python -m json.tool
```

**Errors** · `404` unknown session · `409` already finished · `410` previous UTC day if still in memory · `422` invalid input · `503` unavailable AI or weather.

</details>

<a id="testing"></a>
## 🧪 Testing

From the repository root after installing the test extra, run **either** command. The suite uses local test doubles for external calls. No network or real key is required.

```bash
python -m pytest
# or
earthwitness run-all
```

| Suite | What it checks |
| :--- | :--- |
| [Game](tests/test_game.py) | Rotations, clue progression, aliases, scoring, reveal timing, and sharing |
| [Guards](tests/test_guards.py) | Unicode normalization, word boundaries, secret aliases, and scope filtering |
| [API](tests/test_api.py) | Session lifecycle, offline play, missing keys, failed services, leak retries, and concurrent turn limits |
| [Services](tests/test_services.py) | Weather parsing and caching, LiteLLM arguments, prompt loading, and live-check behavior with test doubles |

Use `earthwitness live-check` separately to exercise external services.

<a id="tree"></a>
## 🗂️ Project structure

<details>
<summary>Browse the 22 files</summary>

```text
EarthWitness/
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── src/earthwitness/
│   ├── __init__.py
│   ├── __main__.py
│   ├── api.py
│   ├── cities.py
│   ├── cli.py
│   ├── game.py
│   ├── guards.py
│   ├── intelligence.py
│   ├── schemas.py
│   ├── weather.py
│   ├── prompts/
│   │   └── earth.txt
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
└── tests/
    ├── test_api.py
    ├── test_game.py
    ├── test_guards.py
    └── test_services.py
```

</details>

<a id="contribute"></a>
## 🤝 Contributing

Know a city well enough to describe it without saying its name? Try improving one clue in [cities.py](src/earthwitness/cities.py).

1. Pick a clue or a question the game handles poorly. Include the example and expected behavior.
2. Keep early clues broad. Save the detail a local would recognize for the landmark clue.
3. Add a focused test, run the offline suite, and open a small pull request. Include a screenshot for UI changes.

Changing catalog order or size changes the daily schedule. Discuss new cities before editing the list.

<a id="roadmap"></a>
## 🗺️ Roadmap

Ideas for future releases, in suggested order.

- [ ] Record the first spoiler-safe gameplay GIF.
- [ ] Expand multilingual question handling and place-name tests.
- [ ] Version the city catalog so new entries preserve historical puzzles.
- [ ] Add durable sessions and request limits for shared deployments.

<a id="faq"></a>
## 💬 FAQ

<details>
<summary>Why did my friend get different weather?</summary>

The date fixes the city. Weather can change between requests, and each server caches conditions for ten minutes. Gemini can also phrase equivalent clues differently.

</details>

<details>
<summary>Can I guess a country if I don't know the city?</summary>

Yes. Enter the country alone or after a comma, as in <code>Osaka, Japan</code>. If the city is wrong but the country matches, you earn partial points. A wrong city alone doesn't imply a country. Use the final guess box for scoring.

</details>

<details>
<summary>Can I resume after refreshing?</summary>

Usually. The browser saves the game ID in local storage. The server holds the round in memory, so a restart or a new UTC day ends access to the old session.

</details>

<details>
<summary>Why does health say AI is configured when questions fail?</summary>

The health endpoint checks whether a key is present. Run <code>earthwitness live-check</code> to check provider access. Credentials, model availability, quota, and network connectivity can all affect the result.

</details>

<a id="limits"></a>
## 🔎 Honest limits

- **Weather:** Open-Meteo supplies modeled current conditions. Upstream updates and local caching can make them differ from what someone outside would feel.
- **AI:** The English-oriented scope filter can reject valid questions. Gemini can make mistakes. Literal name checks cannot catch every translation, encoding, or unmistakable description.
- **Fair play:** The 60-city list and picker are public. Fresh sessions are possible. There are no accounts, persistent leaderboards, or anti-cheat guarantees.
- **Hosting:** Use one worker. Add rate limits and spending controls before exposing a paid key through a public server. AI questions and recent turns go to Gemini, so leave personal details out.

<a id="license"></a>
## 📜 License and attribution

MIT — see [LICENSE](LICENSE).

Weather data by [Open-Meteo](https://open-meteo.com/), attributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Check the [weather API](https://open-meteo.com/en/docs) and [Gemini](https://ai.google.dev/) terms for your deployment.

---

<div align="center">

<strong>What would you ask first?</strong><br>
<a href="#play">Replay the puzzle</a> · <a href="#start">Start today's round</a>

</div>
