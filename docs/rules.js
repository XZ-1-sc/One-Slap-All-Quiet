export const days = [
  { name: "周一", title: "第一声铃", target: 1, seconds: 1.85, hint: "等金色表盘完全露出来再拍。" },
  { name: "周二", title: "床边动静", target: 2, seconds: 1.55, hint: "当心滚出来的是只袜子。" },
  { name: "周三", title: "假装路过", target: 2, seconds: 1.25, hint: "第一次探头一定是假动作。" },
  { name: "周四", title: "轮流叫早", target: 3, seconds: 1.05, hint: "闹钟随时可能突然探头。" },
  { name: "周五", title: "最后一班岗", target: 3, seconds: 0.85, hint: "这次它们露脸的时间最短。" },
];

export class Game {
  screen = "title";
  day = 0;
  noise = 0;

  constructor(random = Math.random) {
    this.random = random;
  }

  start() {
    this.day = 0;
    this.noise = this.score = this.hits = this.misses = this.escapes = 0;
    this.beginDay();
  }

  advanceDay() {
    if (this.screen === "day_clear") {
      this.day++;
      this.beginDay();
    }
  }

  beginDay() {
    this.screen = "play";
    this.dayHits = this.cooldown = 0;
    this.spot = Math.floor(this.random() * 3);
    this.firstLook = true;
    this.lastFake = false;
    this.feedback = "拖鞋就位，盯住三个藏身处。";
    this.setPhase("quiet", 1.2);
  }

  setPhase(phase, seconds) {
    this.phase = phase;
    this.duration = this.remaining = seconds;
  }

  hide() {
    this.setPhase("quiet", 0.65 + this.random() * 0.50);
  }

  disturb(amount, feedback) {
    this.noise = Math.min(100, this.noise + amount);
    this.feedback = feedback;
    if (this.noise === 100) {
      this.screen = "lost";
    } else {
      this.hide();
    }
  }

  hit(spot) {
    if (this.screen !== "play" || this.cooldown > 0) return;
    this.cooldown = 0.38;
    if (this.phase !== "open" || spot !== this.spot) {
      this.misses++;
      this.disturb(24, "啪，打空了！室友翻了个身。");
      return "miss";
    }

    this.hits++;
    this.dayHits++;
    this.score += 100 + Math.round(100 * this.remaining / this.duration);
    if (this.dayHits === days[this.day].target) {
      this.noise = Math.max(0, this.noise - 8);
      this.screen = this.day === days.length - 1 ? "won" : "day_clear";
    } else {
      this.feedback = "拍停一个！留意下一只。";
      this.hide();
    }
    return "hit";
  }

  tick(seconds) {
    if (this.screen !== "play" || seconds <= 0) return;
    this.cooldown = Math.max(0, this.cooldown - seconds);
    while (this.screen === "play" && seconds >= this.remaining) {
      seconds -= this.remaining;
      this.nextPhase();
    }
    if (this.screen === "play") this.remaining -= seconds;
  }

  nextPhase() {
    if (this.phase === "quiet") {
      this.spot = (this.spot + 1 + Math.floor(this.random() * 2)) % 3;
      this.feedback = "有动静……";
      const shortest = this.day >= 3 ? 0.3 : 0.6;
      this.setPhase("clue", shortest + this.random() * (1 - shortest));
    } else if (this.phase === "clue") {
      const fake = (this.firstLook && this.day === 2) ||
        (this.day > 0 && !this.lastFake && this.random() < 0.30);
      this.lastFake = fake;
      this.firstLook = false;
      this.feedback = fake ? "原来是只袜子，稳住！" : "表盘露出来了！";
      this.setPhase(fake ? "fake" : "open", fake ? 0.55 : days[this.day].seconds);
    } else if (this.phase === "open") {
      this.escapes++;
      this.disturb(17, "叮铃！闹钟叫了一声，溜走了。");
    } else {
      this.feedback = "假动作。再等等。";
      this.hide();
    }
  }
}
