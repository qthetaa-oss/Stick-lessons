import math, subprocess, os, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
S = 2  # supersample
BG = (247, 244, 236)
INK = (25, 25, 30)
GREEN = (34, 150, 85)
RED = (222, 64, 55)
GREY = (140, 140, 140)
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FR = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
_fc = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, int(size * S))
    return _fc[k]

LX, RX = 270, 810
EVENTS = []  # (time_sec, kind)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, start, dur): return clamp((t - start) / dur)

class Canvas:
    def __init__(self):
        self.im = Image.new("RGB", (W * S, H * S), BG)
        self.d = ImageDraw.Draw(self.im)
    def line(self, pts, fill=INK, w=10):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=int(w * S), joint="curve")
        for x, y in p:
            r = w * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    def circle(self, cx, cy, r, outline=INK, w=10, fill=None):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
                       outline=outline, width=int(w * S), fill=fill)
    def arc(self, cx, cy, r, a0, a1, fill=INK, w=6):
        self.d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], a0, a1, fill=fill, width=int(w * S))
    def rect(self, x0, y0, x1, y1, fill=None, outline=None, w=0, r=0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill,
                                 outline=outline, width=int(w * S))
    def poly(self, pts, fill=None, outline=INK, w=8):
        p = [(x * S, y * S) for x, y in pts]
        if fill: self.d.polygon(p, fill=fill)
        if outline: self.line(pts + [pts[0]], fill=outline, w=w)
    def text(self, x, y, s, size, fill=INK, bold=True, anchor="mm", scale=1.0, alpha=1.0):
        if scale <= 0.01 or alpha <= 0.01: return
        f = font(max(4, size * scale), bold)
        if alpha < 1:
            fill = tuple(int(BG[i] + (fill[i] - BG[i]) * alpha) for i in range(3))
        self.d.multiline_text((x * S, y * S), s, font=f, fill=fill, anchor=anchor, align="center", spacing=int(8 * S))
    def out(self):
        return self.im.resize((W, H), Image.LANCZOS).tobytes()

def stick(c, cx, base, h=360, mood="neutral", t=0.0, arms="down", color=INK, sweat=False, bob=True):
    by = base - (math.sin(t * 5) * 6 if bob else 0)
    head_r = h * 0.12
    hip = (cx, by - h * 0.42)
    neck = (cx, by - h * 0.76)
    head = (cx, by - h * 0.76 - head_r)
    w = 11
    # legs
    c.line([hip, (cx - h * 0.15, base)], color, w)
    c.line([hip, (cx + h * 0.15, base)], color, w)
    c.line([neck, hip], color, w)
    sh = (cx, neck[1] + h * 0.05)
    a = h * 0.32
    if arms == "down":
        L = [(cx - a * 0.55, sh[1] + a * 0.85)]; R = [(cx + a * 0.55, sh[1] + a * 0.85)]
    elif arms == "up":  # celebrate
        k = math.sin(t * 10) * 10
        L = [(cx - a * 0.6, sh[1] - a * 0.8 + k)]; R = [(cx + a * 0.6, sh[1] - a * 0.8 - k)]
    elif arms == "shrug":
        L = [(cx - a * 0.6, sh[1] + a * 0.2), (cx - a * 0.85, sh[1] - a * 0.25)]
        R = [(cx + a * 0.6, sh[1] + a * 0.2), (cx + a * 0.85, sh[1] - a * 0.25)]
    elif arms == "point_left":
        L = [(cx - a * 1.0, sh[1] - a * 0.15)]; R = [(cx + a * 0.5, sh[1] + a * 0.85)]
    elif arms == "point_right":
        L = [(cx - a * 0.5, sh[1] + a * 0.85)]; R = [(cx + a * 1.0, sh[1] - a * 0.15)]
    elif arms == "head":  # hands on head (stress)
        L = [(cx - a * 0.6, sh[1] - a * 0.1), (cx - head_r * 0.9, head[1] - head_r * 0.2)]
        R = [(cx + a * 0.6, sh[1] - a * 0.1), (cx + head_r * 0.9, head[1] - head_r * 0.2)]
    elif arms == "relax":  # hands behind head
        L = [(cx - a * 0.55, sh[1] - a * 0.6), (cx - head_r * 0.6, head[1] + head_r * 0.1)]
        R = [(cx + a * 0.55, sh[1] - a * 0.6), (cx + head_r * 0.6, head[1] + head_r * 0.1)]
    c.line([sh] + L, color, w)
    c.line([sh] + R, color, w)
    c.circle(head[0], head[1], head_r, outline=color, w=w, fill=BG)
    # face
    ex = head_r * 0.35; ey = head[1] - head_r * 0.15
    for sx in (-1, 1):
        c.circle(head[0] + sx * ex, ey, 5, outline=color, w=5, fill=color)
    mr = head_r * 0.45
    if mood == "happy":
        c.arc(head[0], head[1] + head_r * 0.05, mr, 20, 160, fill=color, w=6)
    elif mood == "sad":
        c.arc(head[0], head[1] + head_r * 0.75, mr, 200, 340, fill=color, w=6)
    elif mood == "shock":
        c.circle(head[0], head[1] + head_r * 0.45, head_r * 0.18, outline=color, w=6)
    else:
        c.line([(head[0] - mr * 0.6, head[1] + head_r * 0.45), (head[0] + mr * 0.6, head[1] + head_r * 0.45)], color, 6)
    if sweat:
        dy = (t * 120) % 60
        sx0 = head[0] + head_r * 1.15; sy0 = head[1] - head_r * 0.3 + dy
        c.poly([(sx0, sy0 - 22), (sx0 - 10, sy0), (sx0 + 10, sy0)], fill=(90, 160, 230), outline=None)
        c.circle(sx0, sy0 + 2, 10, outline=(90, 160, 230), w=1, fill=(90, 160, 230))

def house(c, cx, base, scale=1.0, color=INK, fill=(255, 255, 255)):
    w = 240 * scale; h = 160 * scale; roof = 120 * scale
    x0, x1 = cx - w / 2, cx + w / 2
    c.rect(x0, base - h, x1, base, fill=fill)
    c.poly([(x0, base - h), (x1, base - h), (x1, base), (x0, base)], outline=color, w=9)
    c.poly([(x0 - 25 * scale, base - h), (cx, base - h - roof), (x1 + 25 * scale, base - h)], fill=fill, outline=color, w=9)
    c.poly([(cx - 30 * scale, base), (cx - 30 * scale, base - 80 * scale), (cx + 30 * scale, base - 80 * scale), (cx + 30 * scale, base)], outline=color, w=7)
    c.poly([(x0 + 25 * scale, base - h + 35 * scale), (x0 + 75 * scale, base - h + 35 * scale), (x0 + 75 * scale, base - h + 80 * scale), (x0 + 25 * scale, base - h + 80 * scale)], outline=color, w=6)

def chrome(c, t, show_cols=True):
    # column headers
    c.text(LX, 215, "1970", 78, GREEN)
    c.text(RX, 215, "TODAY", 78, RED)
    c.text(540, 215, "vs", 46, GREY, bold=False)
    if show_cols:
        for y in range(300, 1480, 46):
            c.line([(540, y), (540, y + 20)], (205, 200, 190), 4)

def source(c):
    c.text(540, 1555, "Data: U.S. Census Bureau (1970 vs 2024)", 26, GREY, bold=False)

def fmt_money(v): return "${:,.0f}".format(v)

# ---------------- scenes ----------------
def scene_hook(t, T0):
    c = Canvas()
    p = ease_back(prog(t, 0.0, 0.45))
    c.text(540, 330, "SAME HOUSE.", 112, INK, scale=p)
    p2 = ease_back(prog(t, 0.35, 0.45))
    c.text(540, 470, "1970 vs TODAY", 96, RED, scale=p2)
    p3 = ease_out(prog(t, 0.9, 0.5))
    c.text(540, 590, "the last one hurts", 46, GREY, bold=False, alpha=p3)
    house(c, 540, 1000, 1.25 * ease_back(prog(t, 0.6, 0.5)) + 0.001)
    ps = ease_back(prog(t, 1.0, 0.5))
    if ps > 0.01:
        stick(c, LX, 1450, 360 * ps, "happy", t, "relax", GREEN)
        stick(c, RX, 1450, 360 * ps, "sad", t, "head", RED, sweat=t > 1.6)
        c.text(LX, 1505, "Grandpa", 40, GREEN, alpha=ps)
        c.text(RX, 1505, "You", 40, RED, alpha=ps)
    return c

def make_counter_scene(title, lv, rv, fmt, lmood, rmood, larms, rarms, extra=None, rsweat=False):
    def f(t, T0):
        c = Canvas(); chrome(c, t)
        p = ease_back(prog(t, 0, 0.4))
        c.text(540, 380, title, 74, INK, scale=p)
        k = ease_out(prog(t, 0.6, 1.6))
        if t >= 0.6:
            c.text(LX, 620, fmt(lv * k), 92, GREEN)
            c.text(RX, 620, fmt(rv * k), 92, RED)
        if extra: extra(c, t)
        stick(c, LX, 1450, 340, lmood if t > 2.2 else "neutral", t, larms if t > 2.2 else "down", GREEN)
        stick(c, RX, 1450, 340, rmood if t > 2.2 else "neutral", t, rarms if t > 2.2 else "down", RED, sweat=rsweat and t > 2.2)
        source(c)
        return c
    return f

def income_extra(c, t):
    # cash stacks growing
    k = ease_out(prog(t, 0.6, 1.6))
    for side, x, n in ((0, LX, 1), (1, RX, 10)):
        shown = n * k
        for i in range(int(math.ceil(shown))):
            frac = clamp(shown - i)
            if frac <= 0: continue
            y = 960 - i * 26
            col = (120, 190, 110)
            c.rect(x - 90, y - 20, x - 90 + 180 * frac, y, fill=col, outline=(60, 120, 60), w=3, r=4)
    if t > 2.4:
        c.text(RX, 1010, "~10x more pay", 42, RED, alpha=ease_out(prog(t, 2.4, 0.4)))
        c.text(LX, 1010, "", 42)

def price_extra(c, t):
    s = ease_back(prog(t, 0.2, 0.5))
    if s > 0.02:
        house(c, LX, 1000, 0.85 * s)
        house(c, RX, 1000, 0.85 * s)
    if t > 2.4:
        c.text(RX, 1050, "~18x more expensive", 40, RED, alpha=ease_out(prog(t, 2.4, 0.4)))

def scene_years(t, T0):
    c = Canvas(); chrome(c, t)
    p = ease_back(prog(t, 0, 0.4))
    c.text(540, 360, "Years of FULL salary", 66, INK, scale=p)
    c.text(540, 440, "to buy that house", 56, INK, bold=False, scale=p)
    # blocks fill
    vals = ((LX, 2.68, GREEN, (200, 235, 210)), (RX, 5.0, RED, (248, 210, 205)))
    for x, v, col, fillc in vals:
        k = ease_out(prog(t, 0.7, 2.4)) * v
        for i in range(6):
            y1 = 1010 - i * 66
            frac = clamp(k - i)
            if frac > 0:
                c.rect(x - 110, y1 - 56, x - 110 + 220 * frac, y1, fill=fillc, outline=col, w=5, r=8)
                if frac >= 1:
                    c.text(x, y1 - 28, "1 year", 30, col)
        if t > 0.7:
            c.text(x, 545, "{:.1f}".format(k), 110, col)
    if t > 3.4:
        a = ease_back(prog(t, 3.4, 0.45))
        c.text(540, 1085, "Almost DOUBLE.", 70, RED, scale=a)
    stick(c, LX, 1460, 270, "happy" if t > 3.2 else "neutral", t, "up" if t > 3.2 else "down", GREEN)
    stick(c, RX, 1460, 270, "shock" if t > 3.2 else "neutral", t, "head" if t > 3.2 else "down", RED, sweat=t > 3.2)
    source(c)
    return c

def scene_size(t, T0):
    c = Canvas(); chrome(c, t)
    if t < 2.6:
        p = ease_back(prog(t, 0, 0.4))
        c.text(540, 420, "\"But houses are\nBIGGER today!\"", 76, INK, scale=p)
        p2 = ease_out(prog(t, 0.9, 0.5))
        c.text(LX, 720, "~1,500 sq ft", 54, GREEN, alpha=p2)
        c.text(RX, 720, "2,210 sq ft", 54, RED, alpha=p2)
        house(c, LX, 1080, 0.75 * ease_back(prog(t, 0.9, 0.5)) + 0.001)
        house(c, RX, 1080, 0.95 * ease_back(prog(t, 0.9, 0.5)) + 0.001)
        stick(c, LX, 1450, 320, "neutral", t, "down", GREEN)
        stick(c, RX, 1450, 320, "happy", t, "point_left", RED)
    else:
        tt = t - 2.6
        p = ease_back(prog(tt, 0, 0.4))
        c.text(540, 380, "OK. What does 1 year\nof salary buy?", 64, INK, scale=p)
        k = ease_back(prog(tt, 0.6, 0.7))
        # squares with area proportional to sq ft
        for x, sq, col, fillc in ((LX, 560, GREEN, (200, 235, 210)), (RX, 440, RED, (248, 210, 205))):
            side = math.sqrt(sq) * 13.5 * k
            if side > 2:
                c.rect(x - side / 2, 990 - side, x + side / 2, 990, fill=fillc, outline=col, w=6, r=6)
            if tt > 0.9:
                c.text(x, 990 - side / 2, "~{} sq ft".format(sq), 44, col, alpha=ease_out(prog(tt, 0.9, 0.4)))
        if tt > 2.0:
            c.text(540, 1080, "Still LESS house.", 70, RED, scale=ease_back(prog(tt, 2.0, 0.45)))
        stick(c, LX, 1460, 270, "happy", t, "relax", GREEN)
        stick(c, RX, 1460, 270, "sad" if tt > 2.0 else "neutral", t, "down", RED, sweat=tt > 2.0)
    source(c)
    return c

def scene_end(t, T0):
    c = Canvas(); chrome(c, t, show_cols=False)
    p = ease_back(prog(t, 0, 0.45))
    c.text(540, 470, "Who had it\nEASIER?", 120, INK, scale=p)
    p2 = ease_back(prog(t, 0.8, 0.45))
    c.text(540, 760, "Comment: 1970 or TODAY", 60, RED, scale=p2)
    # bouncing arrow
    if t > 1.2:
        y = 860 + abs(math.sin(t * 6)) * 30
        c.line([(540, y), (540, y + 90)], RED, 12)
        c.line([(505, y + 55), (540, y + 95), (575, y + 55)], RED, 12)
    stick(c, LX, 1450, 340, "happy", t, "relax", GREEN)
    stick(c, RX, 1450, 340, "neutral", t, "shrug", RED)
    source(c)
    return c

SCENES = [
    ("s1", scene_hook, 3.0, [(0.0, "pop"), (0.35, "pop"), (0.6, "pop"), (1.0, "pop")]),
    ("s2", make_counter_scene("Yearly household income", 8730, 83730, fmt_money,
                              "neutral", "happy", "down", "up", income_extra), 5.0,
     [(0.0, "pop"), (0.6, "count"), (2.2, "ding")]),
    ("s3", make_counter_scene("Price of a new house", 23400, 420300, fmt_money,
                              "happy", "shock", "relax", "head", price_extra, rsweat=True), 5.0,
     [(0.0, "pop"), (0.2, "pop"), (0.6, "count"), (2.2, "boom")]),
    ("s4", scene_years, 6.0, [(0.0, "pop"), (0.7, "count"), (3.4, "boom")]),
    ("s5", scene_size, 7.2, [(0.0, "pop"), (0.9, "pop"), (2.6, "pop"), (3.2, "pop"), (4.6, "boom")]),
    ("s6", scene_end, 4.5, [(0.0, "pop"), (0.8, "pop")]),
]

def render(only=None, stills=None):
    os.makedirs("out", exist_ok=True)
    T0 = 0.0
    files = []
    for name, fn, dur, ev in SCENES:
        for et, kind in ev: EVENTS.append((T0 + et, kind))
        if stills is not None:
            for st in stills.get(name, []):
                Image.frombytes("RGB", (W, H), fn(st, T0).out()).save(f"out/{name}_{st}.png")
        elif only is None or name in only:
            tmp = f"out/{name}.tmp.mp4"
            proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                     "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                                     "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
            n = int(round(dur * FPS))
            for i in range(n):
                proc.stdin.write(fn(i / FPS, T0).out())
            proc.stdin.close()
            if proc.wait() == 0:
                os.replace(tmp, f"out/{name}.mp4")
            else:
                sys.exit("ffmpeg failed " + name)
        files.append(f"out/{name}.mp4")
        T0 += dur
    return files, T0

def make_audio(total, path="out/sfx.wav"):
    sr = 44100
    a = np.zeros(int(total * sr) + sr)
    def add(t0, sig):
        i = int(t0 * sr); a[i:i + len(sig)] += sig[:len(a) - i]
    for t0, kind in EVENTS:
        if kind == "pop":
            n = int(0.09 * sr); tt = np.arange(n) / sr
            f = 900 * np.exp(-tt * 30) + 300
            sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 40) * 0.35
            add(t0, sig)
        elif kind == "count":
            for j in range(16):
                n = int(0.03 * sr); tt = np.arange(n) / sr
                sig = np.sin(2 * np.pi * (1400 + j * 40) * tt) * np.exp(-tt * 120) * 0.18
                add(t0 + j * 0.1 * (1 + j / 30), sig)
        elif kind == "ding":
            n = int(0.8 * sr); tt = np.arange(n) / sr
            sig = (np.sin(2 * np.pi * 1318 * tt) + 0.5 * np.sin(2 * np.pi * 1976 * tt)) * np.exp(-tt * 5) * 0.25
            add(t0, sig)
        elif kind == "boom":
            n = int(0.7 * sr); tt = np.arange(n) / sr
            f = 160 * np.exp(-tt * 4) + 40
            sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 5) * 0.6
            add(t0, sig)
    a = a[:int(total * sr)]
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        render(stills={"s1": [2.5], "s2": [3.5], "s3": [3.5], "s4": [5.0], "s5": [1.8, 5.5], "s6": [3.0]})
    else:
        files, total = render()
        make_audio(total)
        with open("out/list.txt", "w") as f:
            for p in files: f.write(f"file '{os.path.basename(p)}'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "out/list.txt",
                        "-c", "copy", "out/video_noaudio.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "out/video_noaudio.mp4", "-i", "out/sfx.wav",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                        "stick_lessons_1970_vs_today.mp4"], check=True)
        print("done", total)
