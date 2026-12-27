"use strict";

const $ = id => document.getElementById(id);
const storageKey = "earthwitness-game-v1";

let game = null;
let busy = false;
let aiEnabled = false;
let target = null;
let revealStarted = 0;

function savedId() {
  try {
    return localStorage.getItem(storageKey);
  } catch {
    return null;
  }
}

function saveId(id) {
  try {
    localStorage.setItem(storageKey, id);
  } catch {
    // The game can still run when browser storage is disabled.
  }
}

async function request(path, body) {
  const options = body === undefined
    ? {}
    : {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(body)
      };

  const response = await fetch(path, options);
  const data = await response.json();

  if (!response.ok) {
    const detail = typeof data.detail === "string"
      ? data.detail
      : "Please check your input.";
    const error = new Error(detail);
    error.status = response.status;
    throw error;
  }

  return data;
}

function showMessage(text = "") {
  $("message").textContent = text;
  $("message").hidden = !text;
}

function setBusy(value, thinking = false) {
  busy = value;
  $("thinking").hidden = !(value && thinking);
  document.querySelectorAll("#controls button, #controls input, #controls textarea")
    .forEach(element => {
      element.disabled = value;
    });

  $("askButton").disabled = value || !aiEnabled;
  $("question").disabled = value || !aiEnabled;

  document.querySelectorAll("#suggestions button").forEach(button => {
    button.disabled = value || !aiEnabled;
  });
}

function bubble(type, label, text) {
  const node = document.createElement("div");
  node.className = "bubble " + type;

  const speaker = document.createElement("span");
  speaker.className = "speaker";
  speaker.textContent = label;

  node.append(speaker, document.createTextNode(text));
  $("history").append(node);
}

function render() {
  const ended = game.outcome !== "playing";

  $("date").textContent = game.day + " · UTC";
  $("remaining").textContent =
    `${game.questions_remaining} / ${game.max_questions}`;
  $("turnLabel").textContent = ended
    ? "Complete"
    : `Turn ${game.questions_used + 1}`;

  $("segments").replaceChildren();

  for (let i = 0; i < game.max_questions; i++) {
    const segment = document.createElement("span");
    segment.className = "segment" + (i < game.questions_used ? " used" : "");
    $("segments").append(segment);
  }

  $("history").replaceChildren();

  bubble(
    "earth",
    "EARTH",
    "I have chosen a place on my surface. Ask me what the sky is doing, " +
    "what surrounds me, or how the air feels. Can you find me?"
  );

  for (const turn of game.history) {
    bubble("player", "YOU", turn.question);
    const label = turn.source === "facts"
      ? "EARTH · GEOGRAPHIC CLUE"
      : turn.source === "guard"
        ? "EARTH · BOUNDARY"
        : "EARTH · LIVE CONDITIONS";
    bubble("earth", label, turn.answer);
  }

  $("history").scrollTop = $("history").scrollHeight;
  $("controls").hidden = ended;
  $("result").hidden = !ended;
  $("finished").hidden = !ended;
  $("warning").hidden = ended || game.questions_remaining !== 1;

  if (!ended) {
    $("mode").textContent = aiEnabled
      ? "GEMINI + OPEN-METEO"
      : "OFFLINE GEOGRAPHY MODE";

    $("question").placeholder = aiEnabled
      ? "What does the air feel like?"
      : "AI is unavailable. Use an offline clue.";

    $("planetTitle").textContent = "Where am I?";
    $("planetDescription").textContent =
      "Ask about my weather, daylight, terrain, and surroundings.";
    $("globeWrap").classList.remove("revealed");
    target = null;
    return;
  }

  const reveal = game.reveal;
  const titles = {
    city: "You found me!",
    country: "You found my country.",
    wrong: "A different corner of Earth.",
    exhausted: "The mystery is revealed."
  };

  $("mode").textContent = "LOCATION REVEALED";
  $("planetTitle").textContent = reveal.city;
  $("planetDescription").textContent =
    `${reveal.country} · ${formatCoordinate(reveal.lat, "N", "S")} ` +
    `${formatCoordinate(reveal.lon, "E", "W")}`;

  $("points").textContent = game.score.toLocaleString();
  $("shareText").textContent = game.share;
  $("finishedTitle").textContent = titles[game.outcome];
  $("finishedDescription").textContent =
    `Today's location was ${reveal.city}, ${reveal.country}. ` +
    `You used ${game.questions_used} of ${game.max_questions} questions.`;

  target = reveal;
  revealStarted = performance.now();
  $("globeWrap").classList.add("revealed");

  if (reducedMotion) {
    drawGlobe(performance.now());
  }
}

function formatCoordinate(value, positive, negative) {
  return `${Math.abs(value).toFixed(2)}°${value >= 0 ? positive : negative}`;
}

async function initialize() {
  showMessage();
  $("retryButton").hidden = true;
  $("controls").hidden = true;
  setBusy(true);

  try {
    const health = await request("/health");
    aiEnabled = health.ai_configured;
    const id = savedId();

    if (id) {
      try {
        game = await request(`/api/game/${encodeURIComponent(id)}`);
      } catch (error) {
        if (![404, 410].includes(error.status)) throw error;
        game = null;
      }
    }

    if (!game) {
      game = await request("/api/game", {});
    }

    saveId(game.game_id);
    render();

    if (!aiEnabled && game.outcome === "playing") {
      showMessage(
        "Gemini is not configured. You can still solve today's mystery " +
        "using offline clues."
      );
    }
  } catch (error) {
    showMessage(error.message || "Could not connect to Earth.");
    $("retryButton").hidden = false;
  } finally {
    setBusy(false);
  }
}

async function action(path, data = {}) {
  if (busy || !game || game.outcome !== "playing") return;

  showMessage();
  setBusy(true, path === "/api/ask");

  try {
    game = await request(path, {game_id: game.game_id, ...data});
    render();

    if (path === "/api/ask") $("question").value = "";
    if (game.outcome !== "playing") {
      $("globeWrap").scrollIntoView({behavior: "smooth", block: "center"});
    }
  } catch (error) {
    showMessage(error.message || "Something went wrong.");

    if ([404, 409, 410].includes(error.status)) {
      game = null;
      $("retryButton").hidden = false;
    }
  } finally {
    setBusy(false);
  }
}

$("askForm").addEventListener("submit", event => {
  event.preventDefault();
  const question = $("question").value.trim();
  if (question) action("/api/ask", {question});
});

$("question").addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    $("askForm").requestSubmit();
  }
});

$("factsButton").addEventListener("click", () => action("/api/facts"));

$("suggestions").addEventListener("click", event => {
  if (event.target.tagName === "BUTTON") {
    $("question").value = event.target.textContent;
    $("question").focus();
  }
});

$("guessForm").addEventListener("submit", event => {
  event.preventDefault();
  const guess = $("guess").value.trim();
  if (!guess || busy) return;

  if (window.confirm(`Submit "${guess}" as your final guess? This ends the game.`)) {
    action("/api/guess", {guess});
  }
});

$("retryButton").addEventListener("click", initialize);

$("shareButton").addEventListener("click", async () => {
  if (!game?.share) return;

  try {
    await navigator.clipboard.writeText(game.share);
    $("shareStatus").textContent = "Result copied. No spoilers!";
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents($("shareText"));
    selection.removeAllRanges();
    selection.addRange(range);
    $("shareStatus").textContent = "Select and copy the highlighted result.";
  }
});

const canvas = $("globe");
const ctx = canvas.getContext("2d");
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const rad = Math.PI / 180;
const center = 320;
const radius = 235;

// Simplified decorative continental outlines, expressed as longitude/latitude.
const continents = [
  [
    [-168,65],[-145,71],[-115,72],[-95,68],[-70,63],
    [-53,51],[-65,44],[-79,35],[-81,25],[-97,22],
    [-90,16],[-84,10],[-77,8],[-85,9],[-99,17],
    [-116,30],[-125,48],[-135,56],[-160,57]
  ],
  [
    [-81,9],[-70,12],[-50,3],[-35,-7],[-39,-19],
    [-53,-30],[-65,-55],[-74,-49],[-72,-31],
    [-80,-12]
  ],
  [
    [-54,82],[-25,80],[-18,70],[-42,59],[-55,64],[-65,76]
  ],
  [
    [-10,36],[-17,22],[-11,6],[9,4],[14,-16],
    [19,-34],[33,-34],[42,-14],[51,11],[43,13],
    [33,31],[12,37]
  ],
  [
    [-10,36],[-9,44],[2,49],[7,56],[21,70],[42,68],
    [64,72],[102,74],[140,70],[169,62],[155,50],
    [135,46],[120,32],[109,20],[105,7],[100,14],
    [91,23],[78,8],[69,23],[57,26],[48,15],[40,31],
    [29,41],[20,39],[12,45],[3,42]
  ],
  [
    [113,-22],[120,-14],[136,-12],[144,-16],[153,-27],
    [148,-38],[131,-33],[115,-35]
  ],
  [[130,31],[137,35],[142,44],[145,43],[141,34],[135,31]],
  [[95,5],[105,1],[115,-7],[110,-8],[100,-3]],
  [[130,-3],[149,-6],[151,-10],[140,-9]],
  [[166,-45],[174,-36],[178,-38],[173,-44],[168,-47]],
  [[-8,50],[-5,58],[0,59],[2,51]],
  [[44,-13],[50,-17],[47,-25],[43,-22]]
];

function insidePolygon(x, y, polygon) {
  let inside = false;

  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const [xi, yi] = polygon[i];
    const [xj, yj] = polygon[j];

    if ((yi > y) !== (yj > y) &&
        x < (xj - xi) * (y - yi) / (yj - yi) + xi) {
      inside = !inside;
    }
  }

  return inside;
}

const land = [];

for (let lat = -78; lat <= 82; lat += 2.2) {
  const step = 2.3 / Math.max(.25, Math.cos(lat * rad));

  for (let lon = -180; lon < 180; lon += step) {
    if (lat < -70 || continents.some(poly => insidePolygon(lon, lat, poly))) {
      land.push([lat, lon]);
    }
  }
}

function project(lat, lon, rotation, tilt) {
  const phi = lat * rad;
  const lambda = lon * rad + rotation;
  const x = Math.cos(phi) * Math.sin(lambda);
  const y = Math.sin(phi);
  const z = Math.cos(phi) * Math.cos(lambda);
  const vertical = y * Math.cos(tilt) - z * Math.sin(tilt);
  const depth = y * Math.sin(tilt) + z * Math.cos(tilt);

  return {
    x: center + radius * x,
    y: center - radius * vertical,
    z: depth
  };
}

function gridLine(points, rotation, tilt) {
  ctx.beginPath();
  let drawing = false;

  for (const [lat, lon] of points) {
    const p = project(lat, lon, rotation, tilt);

    if (p.z <= 0) {
      drawing = false;
      continue;
    }

    if (drawing) ctx.lineTo(p.x, p.y);
    else ctx.moveTo(p.x, p.y);

    drawing = true;
  }

  ctx.stroke();
}

function drawGlobe(time) {
  const rotation = target
    ? -target.lon * rad
    : reducedMotion ? -.4 : time * .00009;

  const tilt = target ? target.lat * rad : .22;

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const glow = ctx.createRadialGradient(center, center, 180, center, center, 310);
  glow.addColorStop(0, "rgba(41,200,205,.24)");
  glow.addColorStop(1, "rgba(41,200,205,0)");
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, 640, 640);

  const sea = ctx.createRadialGradient(240, 210, 20, center, center, radius);
  sea.addColorStop(0, "#225c76");
  sea.addColorStop(.75, "#123950");
  sea.addColorStop(1, "#09283d");

  ctx.beginPath();
  ctx.arc(center, center, radius, 0, Math.PI * 2);
  ctx.fillStyle = sea;
  ctx.fill();
  ctx.strokeStyle = "#68d6e5";
  ctx.lineWidth = 2;
  ctx.stroke();

  ctx.save();
  ctx.clip();

  ctx.strokeStyle = "rgba(130,210,240,.15)";
  ctx.lineWidth = 1;

  for (let lat = -75; lat <= 75; lat += 15) {
    const points = [];
    for (let lon = -180; lon <= 180; lon += 3) points.push([lat, lon]);
    gridLine(points, rotation, tilt);
  }

  for (let lon = -180; lon < 180; lon += 15) {
    const points = [];
    for (let lat = -90; lat <= 90; lat += 3) points.push([lat, lon]);
    gridLine(points, rotation, tilt);
  }

  for (const [lat, lon] of land) {
    const p = project(lat, lon, rotation, tilt);
    if (p.z <= 0) continue;

    ctx.fillStyle = `rgba(104,232,191,${.25 + p.z * .68})`;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 1.5 + p.z * 1.8, 0, Math.PI * 2);
    ctx.fill();
  }

  const shade = ctx.createLinearGradient(150, 180, 500, 480);
  shade.addColorStop(0, "rgba(2,10,25,0)");
  shade.addColorStop(1, "rgba(2,10,25,.48)");
  ctx.fillStyle = shade;
  ctx.fillRect(0, 0, 640, 640);

  if (target) {
    const p = project(target.lat, target.lon, rotation, tilt);
    const phase = reducedMotion ? .5 : ((time - revealStarted) % 1800) / 1800;

    ctx.strokeStyle = `rgba(255,211,128,${1 - phase})`;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 12 + phase * 45, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = "#ffda8d";
    ctx.shadowBlur = 24;
    ctx.shadowColor = "#ffbc46";
    ctx.beginPath();
    ctx.arc(p.x, p.y, 9, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();

  if (!reducedMotion) requestAnimationFrame(drawGlobe);
}

drawGlobe(performance.now());
initialize();
