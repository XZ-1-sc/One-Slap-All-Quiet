"""《一鞋定音》的游戏规则，所有计时均使用秒。"""

import random


DAYS = (
    ("周一", "第一声铃", "一只闹钟。等表盘完全露出来再拍。"),
    ("周二", "床边动静", "两只闹钟。当心滚出来的是只袜子。"),
    ("周三", "假装路过", "两只闹钟。第一次探头一定是假动作。"),
    ("周四", "轮流叫早", "三只闹钟。它们有时磨蹭，有时突然探头。"),
    ("周五", "最后一班岗", "三只闹钟。这次它们露脸的时间最短。"),
)

TARGETS = (1, 2, 2, 3, 3)
OPEN_SECONDS = (1.85, 1.55, 1.25, 1.05, 0.85)


class Game:
    def __init__(self, rng=None):
        self.rng = random.Random() if rng is None else rng
        self.screen = "title"
        self.day = 1
        self.noise = self.score = 0
        self.hits = self.day_hits = self.misses = self.escapes = 0
        self.phase = "quiet"
        self.spot = 0
        self.remaining = self.duration = 0.0
        self.feedback = ""

    @property
    def target(self):
        return TARGETS[self.day - 1]

    def start(self):
        self.day = 1
        self.noise = self.score = 0
        self.hits = self.misses = self.escapes = 0
        self._begin_day()

    def advance_day(self):
        if self.screen == "day_clear":
            self.day += 1
            self._begin_day()

    def _begin_day(self):
        self.screen = "play"
        self.day_hits = 0
        self.spot = self.rng.randrange(3)
        self._cooldown = 0.0
        self._first_look = True
        self._last_fake = False
        self.feedback = DAYS[self.day - 1][2]
        self._phase("quiet", 1.2)

    def _phase(self, name, seconds):
        self.phase = name
        self.duration = self.remaining = seconds

    def _hide(self):
        self._phase("quiet", self.rng.uniform(0.65, 1.15))

    def _disturb(self, amount, reason):
        self.noise = min(100, self.noise + amount)
        self.feedback = reason
        if self.noise == 100:
            self.screen = "lost"
        else:
            self._hide()

    def hit(self, spot):
        if self.screen != "play" or self._cooldown > 0 or spot not in range(3):
            return
        self._cooldown = 0.38
        if self.phase != "open" or spot != self.spot:
            self.misses += 1
            self._disturb(24, "啪，打空了！室友翻了个身。")
            return

        self.hits += 1
        self.day_hits += 1
        self.score += 100 + round(100 * self.remaining / self.duration)
        if self.day_hits == self.target:
            self.noise = max(0, self.noise - 8)
            self.screen = "won" if self.day == len(DAYS) else "day_clear"
            self.feedback = "清静了。室友还在睡。"
        else:
            self.feedback = "拍停一个！留意下一只。"
            self._hide()

    def tick(self, dt):
        if self.screen != "play" or dt <= 0:
            return
        self._cooldown = max(0.0, self._cooldown - dt)
        while self.screen == "play" and dt >= self.remaining:
            dt -= self.remaining
            self._next_phase()
        if self.screen == "play":
            self.remaining -= dt

    def _next_phase(self):
        if self.phase == "quiet":
            self.spot = (self.spot + self.rng.choice((1, 2))) % 3
            self.feedback = "有动静……"
            shortest = 0.3 if self.day >= 4 else 0.6
            self._phase("clue", self.rng.uniform(shortest, 1.0))
        elif self.phase == "clue":
            if self._first_look and self.day == 3:
                fake = True
            else:
                fake = self.day > 1 and not self._last_fake and self.rng.random() < 0.30
            self._last_fake = fake
            self._first_look = False
            if fake:
                self.feedback = "原来是只袜子，稳住！"
                self._phase("fake", 0.55)
            else:
                self.feedback = "表盘露出来了！"
                self._phase("open", OPEN_SECONDS[self.day - 1])
        elif self.phase == "open":
            self.escapes += 1
            self._disturb(17, "叮铃！闹钟叫了一声，溜走了。")
        else:
            self.feedback = "假动作。再等等。"
            self._hide()
