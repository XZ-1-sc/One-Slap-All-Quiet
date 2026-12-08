"""《一鞋定音》图形入口。运行 python game.py 开始游戏。"""

import time
import tkinter as tk

from dorm_art import draw_room, draw_spot
from dorm_audio import Audio
from dorm_rules import DAYS, Game


BG = "#101d2b"
PANEL = "#1b3041"
EDGE = "#3a5361"
INK = "#f4ebd4"
MUTED = "#afc4c6"
MINT = "#91d6bb"
GOLD = "#ffca70"
CORAL = "#fc9b83"
FONT = "Microsoft YaHei"
SPOTS = ("床底", "书桌下", "纸箱旁")
CENTERS = (181, 480, 779)


class App:
    def __init__(self, root):
        self.root = root
        root.title("一鞋定音 · 宿舍五日挑战")
        root.resizable(False, False)
        self.c = tk.Canvas(root, width=960, height=640, bg=BG,
                           highlightthickness=0)
        self.c.pack()
        self.game = Game()
        self.audio = Audio()
        self.selected = 0
        self.paused = False
        self.pressed = set()
        self.impact_spot = None
        self.impact_good = False
        self.impact_end = 0.0
        self.room_state = None
        self.ui_state = None
        self.previous_time = time.monotonic()
        self.c.bind("<Button-1>", self.click)
        self.c.bind("<Motion>", self.hover)
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        root.bind("<FocusOut>", self.focus_out)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.c.focus_set()
        self.audio.background(True)
        self.render(self.previous_time)
        self.frame()

    def text(self, x, y, value, size=16, color=INK, bold=False,
             anchor="w", mono=False):
        family = "Consolas" if mono else FONT
        self.c.create_text(x, y, text=value, anchor=anchor, fill=color,
                           font=(family, -size, "bold" if bold else "normal"),
                           tags="ui")

    def box(self, x1, y1, x2, y2, fill, outline="", width=1):
        self.c.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline,
                                width=width, tags="ui")

    def button(self, x1, y1, x2, y2, label, primary=False):
        color = GOLD if primary else PANEL
        self.box(x1, y1, x2, y2, color, GOLD if primary else EDGE)
        self.text((x1 + x2) / 2, (y1 + y2) / 2, label, 18,
                  BG if primary else INK, True, "center")

    def header(self):
        g = self.game
        self.text(32, 42, "一鞋定音", 40, INK, True)
        self.text(34, 84, "赶在全寝醒来前，拍停逃跑的闹钟。", 16, MUTED)
        self.text(928, 24, "宿舍五日挑战", 14, MUTED, anchor="e")
        for i, day in enumerate(DAYS):
            x = 630 + 61 * i
            done = (i + 1 < g.day or
                    (i + 1 == g.day and g.screen in ("day_clear", "won")))
            active = i + 1 == g.day and g.screen != "title"
            fill = MINT if done else GOLD if active else PANEL
            self.box(x, 44, x + 54, 79, fill)
            self.text(x + 27, 61, day[0], 15,
                      BG if done or active else MUTED, True, "center")
        if self.audio.available:
            label = "M  开启声音" if self.audio.muted else "M  静音"
            self.text(928, 95, label, 14, MUTED, anchor="e")

        self.box(32, 112, 928, 146, PANEL)
        day_label, title, _ = DAYS[g.day - 1]
        scene_label = "清晨的宿舍" if g.screen == "title" else f"{day_label}  /  {title}"
        self.box(44, 125, 50, 132, MINT)
        self.text(61, 129, scene_label, 15, INK, True)
        self.text(559, 129, "室友惊醒值", 14, MUTED)
        self.box(648, 123, 830, 135, BG)
        if g.noise:
            self.box(648, 123, 648 + 182 * g.noise / 100, 135,
                     CORAL if g.noise >= 65 else GOLD)
        self.text(913, 129, f"{g.noise:>3} / 100", 16, INK, True, "e", True)

    def play_controls(self):
        g = self.game
        for i, (x, name) in enumerate(zip(CENTERS, SPOTS)):
            active = i == self.selected
            self.box(x - 148, 455, x + 148, 500, PANEL)
            if active:
                self.box(x - 148, 497, x + 148, 500, GOLD)
            self.box(x - 55, 465, x - 30, 489, GOLD if active else EDGE)
            self.text(x - 42, 477, str(i + 1), 16, BG if active else INK,
                      True, "center", True)
            self.text(x - 13, 477, name, 17, GOLD if active else INK, True)

        _, _, hint = DAYS[g.day - 1]
        feedback = "拖鞋就位，盯住三个藏身处。" if g.feedback == hint else g.feedback
        self.text(34, 533, feedback, 21, INK, True)
        self.text(34, 565, hint, 15, MUTED)
        self.text(927, 533, f"今日拍停  {g.day_hits} / {g.target}", 20,
                  MINT, True, "e")
        self.text(928, 565, f"得分  {g.score}", 16, MUTED, anchor="e")
        self.box(32, 588, 928, 589, EDGE)
        self.text(33, 610, "点击藏身处或按 1 / 2 / 3 拍击    ·    ← → 选择，空格拍击",
                  15, MUTED)
        self.button(796, 595, 928, 628, "暂停  Esc")

    def summary_controls(self):
        g = self.game
        if g.screen == "title":
            heading = "五个清晨，别吵醒上铺。"
            detail = "等金色闹钟露出表盘再拍。拍空会砸响地板，漏拍会响铃。"
            foot = "鼠标点击藏身处，或按 1 / 2 / 3 拍击。惊醒值达到 100 即告失败。"
            action = "开始挑战"
        elif g.screen == "day_clear":
            heading = f"{DAYS[g.day - 1][0]}过关，全寝还在睡。"
            detail = f"明早 · {DAYS[g.day][1]}　{DAYS[g.day][2]}"
            foot = f"本周已拍停 {g.hits} 个闹钟　 ·　 当前得分 {g.score}"
            action = f"迎接{DAYS[g.day][0]}"
        else:
            won = g.screen == "won"
            heading = "五天全胜，好梦保住了！" if won else "上铺坐起来了。"
            detail = ("最后一只闹钟也安静了，整个寝室睡到了周末。"
                      if won else f"{DAYS[g.day - 1][0]}的惊醒值已满。室友醒了，本次挑战结束。")
            foot = (f"总分 {g.score}　 ·　 拍停 {g.hits}　 ·　 拍空 {g.misses}"
                    f"　 ·　 漏拍 {g.escapes}")
            action = "再玩一周"
        self.text(34, 490, heading, 27,
                  CORAL if g.screen == "lost" else INK, True)
        self.text(34, 534, detail, 16, MUTED)
        self.box(32, 577, 928, 578, EDGE)
        self.text(34, 608, foot, 15, MUTED)
        self.button(709, 483, 928, 549, action, True)
        self.text(819, 607, "按 Enter 继续", 15, MUTED, anchor="center")

    def render(self, now):
        g = self.game
        room = (g.day, g.screen == "lost")
        if self.room_state != room:
            self.c.delete("all")
            draw_room(self.c, g.day, awake=room[1])
            self.room_state = room
            self.ui_state = None
        ui = (g.screen, g.day, g.noise, g.feedback, g.hits, g.misses,
              g.escapes, g.score, self.selected, self.paused, self.audio.muted)
        if self.ui_state != ui:
            self.c.delete("ui")
            self.header()
            if g.screen == "play":
                self.play_controls()
            else:
                self.summary_controls()
            if self.paused:
                self.box(248, 218, 712, 383, BG, MINT, 2)
                self.text(480, 250, "已暂停", 28, INK, True, "center")
                self.text(480, 290, "室友和闹钟都在等你。", 16, MUTED, anchor="center")
                self.button(375, 316, 585, 362, "继续游戏", True)
            self.ui_state = ui

        self.c.delete("motion")
        if self.paused:
            return
        if g.screen == "title":
            draw_spot(self.c, 1, "open", 0.5)
        elif g.screen == "play" and g.phase != "quiet":
            progress = 1 - g.remaining / g.duration
            draw_spot(self.c, g.spot, g.phase, max(0, min(1, progress)))
        if self.impact_spot is not None and now < self.impact_end:
            self.draw_slap((self.impact_end - now) / 0.28)

    def draw_slap(self, strength):
        x = CENTERS[self.impact_spot]
        y = 388 - 16 * strength
        # A diagonal rubber sole with a contrasting toe strap.
        sole = (-31, 12, -31, 3, -12, -16, -3, -16, 8, -6,
                8, 3, -13, 23, -22, 23)
        points = [(x + sole[i], y + sole[i + 1]) for i in range(0, len(sole), 2)]
        self.c.create_polygon(points, fill=MINT, outline=BG, width=3, tags="motion")
        self.c.create_line(x-21, y-3, x-11, y-2, x-7, y+7,
                           fill=PANEL, width=5, tags="motion")
        self.c.create_text(x+20, y-9, text="啪！" if self.impact_good else "咚！",
                           fill=GOLD if self.impact_good else CORAL, anchor="w",
                           font=(FONT, -24, "bold"), tags="motion")

    def frame(self):
        now = time.monotonic()
        g = self.game
        running = g.screen == "play" and not self.paused
        if running:
            escapes = g.escapes
            g.tick(now - self.previous_time)
            if g.escapes != escapes:
                if g.screen == "lost":
                    self.audio.background(False)
                    self.audio.effect("lost_alarm")
                else:
                    self.audio.effect("alarm")
        self.previous_time = now
        if running or self.impact_spot is not None:
            if now >= self.impact_end:
                self.impact_spot = None
            self.render(now)
        self.timer = self.root.after(33, self.frame)

    def hit(self, spot):
        g = self.game
        if self.paused or g.screen != "play":
            return
        self.selected = spot
        before = (g.hits, g.misses)
        g.hit(spot)
        if before != (g.hits, g.misses):
            self.impact_spot = spot
            self.impact_good = g.hits > before[0]
            self.impact_end = time.monotonic() + 0.28
            if g.screen != "play":
                self.audio.background(False)
            if self.impact_good:
                self.audio.effect("hit" if g.screen == "play" else g.screen)
            else:
                self.audio.effect("lost_miss" if g.screen == "lost" else "miss")
        self.render(time.monotonic())

    def primary_action(self):
        if self.paused:
            self.toggle_pause()
            return
        if self.game.screen == "day_clear":
            self.game.advance_day()
        elif self.game.screen in ("title", "lost", "won"):
            self.game.start()
        else:
            return
        self.selected = 0
        self.impact_spot = None
        self.audio.stop_effect()
        self.audio.background(True)
        self.previous_time = time.monotonic()
        self.render(self.previous_time)

    def toggle_pause(self):
        if self.game.screen == "play":
            self.paused = not self.paused
            self.audio.stop_effect()
            self.audio.background(not self.paused)
            self.previous_time = time.monotonic()
            self.render(self.previous_time)

    def focus_out(self, _event):
        def pause_if_away():
            if self.root.focus_displayof() is None:
                self.pressed.clear()
                if self.game.screen == "play" and not self.paused:
                    self.toggle_pause()
        self.root.after_idle(pause_if_away)

    def key_down(self, event):
        key = event.keysym
        if key in self.pressed:
            return
        self.pressed.add(key)
        if key == "Escape":
            self.toggle_pause()
        elif key.lower() == "m" and self.audio.available:
            self.audio.muted = not self.audio.muted
            self.audio.stop_effect()
            self.audio.background(self.game.screen in ("title", "play") and not self.paused)
            self.render(time.monotonic())
        elif key in ("Return", "KP_Enter"):
            self.primary_action()
        elif self.game.screen == "play" and not self.paused:
            if key in ("Left", "Right"):
                self.selected = (self.selected + (1 if key == "Right" else -1)) % 3
                self.render(time.monotonic())
            elif key == "space":
                self.hit(self.selected)
            elif key in ("1", "2", "3", "KP_1", "KP_2", "KP_3"):
                self.hit(int(key[-1]) - 1)

    def key_up(self, event):
        self.pressed.discard(event.keysym)

    def target_at(self, x, y):
        if self.paused:
            if 375 <= x <= 585 and 316 <= y <= 362:
                return "primary"
        elif self.game.screen != "play":
            if 709 <= x <= 928 and 483 <= y <= 549:
                return "primary"
        elif 32 <= x < 928 and 146 <= y <= 500:
            return min((x - 32) // 299, 2)
        elif 796 <= x <= 928 and 595 <= y <= 628:
            return "pause"
        return None

    def click(self, event):
        self.c.focus_set()
        target = self.target_at(event.x, event.y)
        if target == "primary":
            self.primary_action()
        elif target == "pause":
            self.toggle_pause()
        elif isinstance(target, int):
            self.hit(target)

    def hover(self, event):
        target = self.target_at(event.x, event.y)
        self.c.configure(cursor="hand2" if target is not None else "")
        if isinstance(target, int) and self.selected != target:
            self.selected = target
            self.render(time.monotonic())

    def close(self):
        self.root.after_cancel(self.timer)
        self.audio.close()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
