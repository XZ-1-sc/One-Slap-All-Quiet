import { days, Game } from "./rules.js";

const game = new Game();
const byId = (id) => document.getElementById(id);
const scene = byId("room");
const background = byId("room-image");
const target = byId("target");
const impact = byId("impact");
const action = byId("action");
const pauseButton = byId("pause");
const soundButton = byId("sound");
const spots = [...document.querySelectorAll("[data-spot]")];
const week = [...document.querySelectorAll("#days li")];
const audioNames = ["music", "hit", "miss", "alarm", "day_clear", "won", "lost_miss", "lost_alarm"];
const audio = Object.fromEntries(audioNames.map((name) => [name, new Audio(`./assets/${name}.wav`)]));
audio.music.loop = true;
audio.music.volume = 0.64;

// Preload the small scene images so a later day or short clue never waits for a download.
const images = [...days.map((_, index) => `room-${index + 1}`), "clue", "fake", "open"].map((name) => {
  const image = new Image();
  image.src = `./assets/${name}.png`;
  return image;
});

let selected = 0;
let paused = false;
let muted = false;
let impactTimer;
let currentEffect;

function startMusic() {
  if (!muted) audio.music.play().catch(() => {});
}

function silence() {
  audio.music.pause();
  currentEffect?.pause();
}

function effect(name) {
  if (muted) return;
  currentEffect?.pause();
  currentEffect = audio[name];
  currentEffect.currentTime = 0;
  currentEffect.play().catch(() => {});
}

function spotPosition(spot) {
  return `${((149 + 299 * spot) / 896) * 100}%`;
}

function render() {
  const { screen, day, phase, noise } = game;
  const playing = screen === "play";
  const inGame = screen !== "title";
  const today = days[day];
  const showingTarget = screen === "title" || (playing && !paused && phase !== "quiet");

  byId("scene-name").textContent = inGame ? `${today.name} / ${today.title}` : "清晨的宿舍";
  byId("noise-meter").value = noise;
  byId("noise-meter").toggleAttribute("data-danger", noise >= 65);
  byId("noise-number").textContent = `${noise} / 100`;
  if (background.src !== images[day].src) background.src = images[day].src;
  byId("awake").hidden = screen !== "lost";
  scene.toggleAttribute("data-playing", playing && !paused);
  target.hidden = !showingTarget;
  if (showingTarget) {
    const sprite = playing ? phase : "open";
    if (target.dataset.phase !== sprite) {
      target.src = `./assets/${sprite}.png`;
      target.dataset.phase = sprite;
    }
    target.style.setProperty("--spot", spotPosition(playing ? game.spot : 1));
  }

  spots.forEach((button, index) => {
    button.disabled = !playing || paused;
    button.toggleAttribute("data-selected", playing && index === selected);
  });
  week.forEach((label, index) => {
    const isCleared = index < day || (index === day && (screen === "day_clear" || screen === "won"));
    label.toggleAttribute("data-cleared", isCleared);
    if (inGame && index === day && !isCleared) label.setAttribute("aria-current", "step");
    else label.removeAttribute("aria-current");
  });
  byId("daily").hidden = !inGame;
  byId("score").hidden = !inGame;
  if (inGame) {
    byId("daily").textContent = `今日拍停 ${game.dayHits} / ${today.target}`;
    byId("score").textContent = `得分 ${game.score}`;
  }
  pauseButton.hidden = !playing || paused;
  soundButton.setAttribute("aria-pressed", String(muted));
  byId("sound-label").textContent = muted ? "已静音" : "声音开启";

  let headline;
  let detail;
  let label;
  if (paused) {
    headline = "已暂停";
    detail = "点击继续，回到刚才的进度。";
    label = "继续游戏";
  } else if (screen === "title") {
    headline = "五个清晨，别吵醒上铺。";
    detail = "等金色表盘露出再拍。拍空或漏拍会增加惊醒值，满 100 就输了。";
    label = "开始挑战";
  } else if (playing) {
    headline = game.feedback;
    detail = today.hint;
  } else if (screen === "day_clear") {
    headline = `${today.name}过关，全寝还在睡。`;
    detail = `本周已拍停 ${game.hits} 只闹钟。明早，${days[day + 1].hint}`;
    label = `迎接${days[day + 1].name}`;
  } else {
    headline = screen === "won" ? "五天全胜，好梦保住了！" : "上铺坐起来了。";
    detail = `拍停 ${game.hits} 只 · 拍空 ${game.misses} 次 · 漏拍 ${game.escapes} 次`;
    label = "再玩一周";
  }
  byId("headline").textContent = headline;
  byId("detail").textContent = detail;
  action.hidden = !label;
  if (label) {
    action.firstChild.textContent = `${label} `;
    if (paused || (inGame && !playing)) action.focus({ preventScroll: true });
  }
}

function performAction() {
  if (paused) {
    paused = false;
  } else if (game.screen === "day_clear") {
    game.advanceDay();
    selected = 0;
  } else if (game.screen !== "play") {
    game.start();
    selected = 0;
    audio.music.currentTime = 0;
  } else {
    return;
  }
  silence();
  startMusic();
  render();
  spots[selected].focus({ preventScroll: true });
}

function pause() {
  if (game.screen !== "play" || paused) return;
  paused = true;
  silence();
  render();
}

function toggleSound() {
  muted = !muted;
  if (muted) silence();
  else if (game.screen === "play" && !paused) startMusic();
  render();
}

function slap(spot) {
  if (game.screen !== "play" || paused) return;
  selected = spot;
  const result = game.hit(spot);
  if (result) {
    if (game.screen !== "play") audio.music.pause();
    if (game.screen === "lost") effect("lost_miss");
    else effect(game.screen === "play" ? result : game.screen);
    impact.style.setProperty("--spot", spotPosition(spot));
    impact.textContent = result === "hit" ? "啪！" : "咚！";
    impact.removeAttribute("data-kind");
    void impact.offsetWidth;
    impact.dataset.kind = result;
    clearTimeout(impactTimer);
    impactTimer = setTimeout(() => impact.removeAttribute("data-kind"), 270);
  }
  render();
}

let previous = performance.now();
function frame(now) {
  if (game.screen === "play" && !paused) {
    const before = game.feedback;
    const phase = game.phase;
    const escapes = game.escapes;
    game.tick(Math.min(0.10, (now - previous) / 1000));
    if (escapes !== game.escapes) {
      if (game.screen === "lost") audio.music.pause();
      effect(game.screen === "lost" ? "lost_alarm" : "alarm");
    }
    if (game.phase !== phase || game.feedback !== before || escapes !== game.escapes) render();
  }
  previous = now;
  requestAnimationFrame(frame);
}

spots.forEach((button, index) => button.addEventListener("click", () => slap(index)));
scene.addEventListener("click", (event) => {
  const rect = scene.getBoundingClientRect();
  slap(Math.min(2, Math.max(0, Math.floor((event.clientX - rect.left) * 3 / rect.width))));
});
action.addEventListener("click", performAction);
pauseButton.addEventListener("click", pause);
soundButton.addEventListener("click", toggleSound);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) pause();
});
document.addEventListener("keydown", (event) => {
  if (event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
  const key = event.key.toLowerCase();
  if (key === "m") {
    event.preventDefault();
    toggleSound();
  } else if (key === "escape") {
    event.preventDefault();
    if (paused) performAction();
    else pause();
  } else if (key === "enter" && !action.hidden && !event.target.closest("button")) {
    event.preventDefault();
    performAction();
  } else if (game.screen === "play" && !paused) {
    if (key === "arrowleft" || key === "arrowright") {
      event.preventDefault();
      selected = (selected + (key === "arrowright" ? 1 : 2)) % 3;
      render();
      spots[selected].focus({ preventScroll: true });
    } else if (key === " " && event.target !== pauseButton && event.target !== soundButton) {
      event.preventDefault();
      slap(selected);
    } else if (["1", "2", "3"].includes(key)) {
      event.preventDefault();
      slap(Number(key) - 1);
    }
  }
});
action.disabled = soundButton.disabled = false;
render();
requestAnimationFrame(frame);
