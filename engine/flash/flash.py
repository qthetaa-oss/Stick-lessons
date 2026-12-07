"""Stick Lessons – "flash" TikTok edits (silent, cuts on a 150 BPM hardstyle grid).
64 beats = 25.6 s, drop on beat 32 (12.8 s). The owner adds a trending hardstyle song in TikTok.
usage: python3 flash.py <edit> still t1 t2 ...   |   python3 flash.py <edit> video out.mp4
"""
import math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 2
B = 0.4
DUR = 64 * B
DROP = 32
FD = "/usr/share/fonts/opentype/inter/"
_FC = {}
def F(size, w="Black"):
    k = (int(size), w)
    if k not in _FC: _FC[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", int(size * SS))
    return _FC[k]
WHITE, GREY, DIM = (245, 245, 245), (150, 150, 158), (70, 70, 76)
GREEN, RED, BG = (57, 229, 140), (235, 72, 72), (10, 10, 12)

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def mix(c, f, k): return tuple(int(a + (b - a) * k) for a, b in zip(c, f))

# ---------------- background ----------------
_yy, _xx = np.mgrid[0:H, 0:W]
_R = np.sqrt(((_xx - 540) / 800) ** 2 + ((_yy - 900) / 1200) ** 2)
def bg(tint=(0, 0, 0), k=0.0):
    base = 10 + 22 * np.clip(1 - _R, 0, 1) ** 1.5
    rgb = np.stack([base + tint[0] * k * np.clip(1 - _R, 0, 1), base + tint[1] * k * np.clip(1 - _R, 0, 1),
                    base * 1.05 + tint[2] * k * np.clip(1 - _R, 0, 1)], -1)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((W * SS, H * SS))
_BG = {}
def background(name="plain"):
    if name not in _BG:
        _BG[name] = {"plain": lambda: bg(), "green": lambda: bg((30, 120, 70), 0.9), "red": lambda: bg((120, 25, 25), 0.9)}[name]()
    return _BG[name].copy()

# ---------------- stick figure ----------------
def P(x, y): return np.array([x, y], float)
def pose(name, ph):
    """joint positions in units of figure height (feet at y=0, head ~ -0.9). ph = beat phase (radians)."""
    s = math.sin(ph); c = abs(math.sin(ph))
    j = dict(head=P(0, -0.88), neck=P(0, -0.76), hip=P(0, -0.42),
             lk=P(-0.06, -0.2), lf=P(-0.1, 0), rk=P(0.06, -0.2), rf=P(0.1, 0),
             le=P(-0.12, -0.58), lh=P(-0.15, -0.42), re=P(0.12, -0.58), rh=P(0.15, -0.42), prop=None)
    if name == "phone":      # sitting on couch, head down, phone glow
        j.update(head=P(0.05, -0.62), neck=P(0.02, -0.52), hip=P(-0.04, -0.2),
                 lk=P(0.2, -0.22), lf=P(0.22, 0), rk=P(0.22, -0.2), rf=P(0.26, 0),
                 le=P(0.02, -0.34), lh=P(0.14, -0.4), re=P(0.08, -0.34), rh=P(0.16, -0.42), prop=("phone", P(0.16, -0.43)))
    elif name == "desk":     # sitting at a desk, typing on laptop
        tp = 0.015 * s
        j.update(head=P(-0.02, -0.66), neck=P(-0.04, -0.55), hip=P(-0.1, -0.22),
                 lk=P(0.1, -0.24), lf=P(0.12, 0), rk=P(0.12, -0.22), rf=P(0.15, 0),
                 le=P(0.02, -0.38), lh=P(0.2, -0.36 + tp), re=P(0.05, -0.38), rh=P(0.24, -0.36 - tp), prop=("laptop", P(0.3, -0.33)))
    elif name == "sleep":
        j = dict(head=P(-0.42, -0.14), neck=P(-0.32, -0.12), hip=P(0.02, -0.12), lk=P(0.2, -0.12), lf=P(0.38, -0.12),
                 rk=P(0.2, -0.1), rf=P(0.38, -0.1), le=P(-0.18, -0.13), lh=P(-0.04, -0.12), re=P(-0.18, -0.11), rh=P(-0.04, -0.1), prop=("bed", None))
    elif name == "run":
        s = math.copysign(abs(s) ** 0.25, s)
        j.update(head=P(0.06, -0.87), neck=P(0.04, -0.75), hip=P(0, -0.42),
                 lk=P(0.12 * s, -0.22), lf=P(0.2 * s - 0.04, -0.02 + 0.06 * max(0, s)),
                 rk=P(-0.12 * s, -0.22), rf=P(-0.2 * s - 0.04, -0.02 + 0.06 * max(0, -s)),
                 le=P(-0.12 * s, -0.6), lh=P(-0.16 * s + 0.06, -0.5), re=P(0.12 * s, -0.6), rh=P(0.16 * s + 0.06, -0.5))
    elif name == "lift":
        up = 0.08 * c
        j.update(le=P(-0.18, -0.86 - up), lh=P(-0.2, -1.0 - up), re=P(0.18, -0.86 - up), rh=P(0.2, -1.0 - up),
                 lk=P(-0.1, -0.2), lf=P(-0.14, 0), rk=P(0.1, -0.2), rf=P(0.14, 0), prop=("bar", P(0, -1.0 - up)))
    elif name == "read":
        j.update(head=P(0.02, -0.64), neck=P(0, -0.54), hip=P(-0.06, -0.2),
                 lk=P(0.16, -0.22), lf=P(0.18, 0), rk=P(0.18, -0.2), rf=P(0.22, 0),
                 le=P(0.0, -0.36), lh=P(0.12, -0.46), re=P(0.06, -0.36), rh=P(0.16, -0.46), prop=("book", P(0.15, -0.5)))
    elif name == "cheer":
        b = 0.03 * c
        j.update(head=P(0, -0.9 - b), neck=P(0, -0.78 - b), le=P(-0.16, -0.92 - b), lh=P(-0.22, -1.06 - b),
                 re=P(0.16, -0.92 - b), rh=P(0.22, -1.06 - b))
    elif name == "sad":
        j.update(head=P(0.08, -0.78), neck=P(0.04, -0.7), le=P(-0.06, -0.56), lh=P(-0.04, -0.42), re=P(0.12, -0.56), rh=P(0.12, -0.42))
    elif name == "laugh":
        lean = 0.03 * s
        j.update(head=P(-0.05 + lean, -0.9), neck=P(-0.03 + lean, -0.78), le=P(-0.06, -0.58), lh=P(0.02, -0.46),
                 re=P(0.1, -0.6), rh=P(0.04, -0.48), prop=("ha", P(-0.05, -1.08)))
    elif name == "walk":
        a = 0.08 * s
        j.update(lk=P(a, -0.2), lf=P(2 * a, 0), rk=P(-a, -0.2), rf=P(-2 * a, 0), lh=P(-0.15 - a, -0.42), rh=P(0.15 + a, -0.42))
    return j

def figure(d, x, y, h, name, ph=0.0, col=WHITE, flip=False):
    j = pose(name, ph + (math.pi / 2 if name in ("run", "walk") else 0)); sx = -1 if flip else 1
    q = lambda p: ((x + sx * p[0] * h) * SS, (y + p[1] * h) * SS)
    w = max(2, int(0.045 * h * SS))
    pr = j.get("prop")
    if pr and pr[0] == "bed":
        d.rounded_rectangle([q(P(-0.56, -0.06))[0] if not flip else q(P(0.56, -0.06))[0], q(P(0, -0.06))[1],
                             q(P(0.56, 0.06))[0] if not flip else q(P(-0.56, 0.06))[0], q(P(0, 0.06))[1]], radius=10 * SS, fill=(60, 60, 68))
    if pr and pr[0] in ("phone", "read", "book") or name in ("phone", "read"):
        sofa = [q(P(-0.2, -0.22)), q(P(0.3, 0.0))]
        d.rounded_rectangle([min(sofa[0][0], sofa[1][0]), sofa[0][1], max(sofa[0][0], sofa[1][0]), sofa[1][1]], radius=8 * SS, fill=(48, 48, 56))
    if name == "desk":
        a, b = q(P(0.12, -0.3)), q(P(0.5, -0.27)); d.rectangle([min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]], fill=(80, 80, 88))
        a, b = q(P(0.42, -0.27)), q(P(0.46, 0)); d.rectangle([min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]], fill=(80, 80, 88))
        a, b = q(P(-0.2, -0.22)), q(P(0.0, -0.18)); d.rectangle([min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]], fill=(70, 70, 78))
    segs = [("hip", "lk", "lf"), ("hip", "rk", "rf"), ("hip", "neck"), ("neck", "le", "lh"), ("neck", "re", "rh")]
    for sg in segs:
        d.line([q(j[k]) for k in sg], fill=col, width=w, joint="curve")
        for k in sg: hx, hy = q(j[k]); d.ellipse([hx - w / 2, hy - w / 2, hx + w / 2, hy + w / 2], fill=col)
    hx, hy = q(j["head"]); r = 0.085 * h * SS
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=col)
    if pr:
        kind, p = pr
        if kind == "phone":
            px, py = q(p); d.rounded_rectangle([px - 0.03 * h * SS, py - 0.05 * h * SS, px + 0.03 * h * SS, py + 0.05 * h * SS], radius=4 * SS, fill=(150, 200, 255))
        elif kind == "laptop":
            px, py = q(p)
            d.polygon([(px - 0.12 * h * SS * sx, py), (px + 0.06 * h * SS * sx, py), (px + 0.1 * h * SS * sx, py - 0.14 * h * SS), (px - 0.02 * h * SS * sx, py - 0.14 * h * SS)], fill=GREEN)
        elif kind == "bar":
            px, py = q(p); d.line([(px - 0.36 * h * SS, py), (px + 0.36 * h * SS, py)], fill=GREY, width=w)
            for e in (-1, 1): d.rounded_rectangle([px + e * 0.32 * h * SS - 0.03 * h * SS, py - 0.09 * h * SS, px + e * 0.32 * h * SS + 0.03 * h * SS, py + 0.09 * h * SS], radius=4 * SS, fill=GREY)
        elif kind == "book":
            px, py = q(p); d.rectangle([px - 0.07 * h * SS, py - 0.05 * h * SS, px + 0.07 * h * SS, py + 0.05 * h * SS], fill=GREEN)
        elif kind == "ha":
            px, py = q(p); f = F(0.09 * h, "Black"); d.text((px, py), "HA", font=f, fill=GREY, anchor="mm")

# ---------------- text helpers ----------------
def text(d, y, s, size, col=WHITE, k=1.0, punch=0.0, maxw=980):
    size = size * (1 + 0.08 * punch)
    f = F(size)
    while d.textlength(s, font=f) > maxw * SS and size > 20:
        size *= 0.94; f = F(size)
    a = mix(BG, col, k)
    d.text((W * SS / 2, (y + (1 - k) * 25) * SS), s, font=f, fill=a, anchor="mm")

def label(d, x, y, s, col, size=34):
    f = F(size, "Bold"); w = d.textlength(s, font=f)
    d.rounded_rectangle([x * SS - w / 2 - 18 * SS, (y - 30) * SS, x * SS + w / 2 + 18 * SS, (y + 30) * SS], radius=30 * SS, fill=col)
    d.text((x * SS, y * SS), s, font=f, fill=(12, 12, 14), anchor="mm")

# ---------------- shots ----------------
# a shot: (beat0, beats, kind, params)
def shot_text(d, img, lt, p):
    lines = p["lines"]
    for i, (s, size, col, at) in enumerate(lines):
        if lt >= at * B:
            k = 1.0 if at == 0 else ease((lt - at * B) / 0.12)
            text(d, p.get("y", 860) + i * size * 1.25 - (len(lines) - 1) * size * 0.6, s, size, col, k, punch=max(0, 1 - (lt % B) / 0.15) * p.get("punch", 1))
    if "fig" in p:
        name, col = p["fig"]; figure(d, 540, 1440, 360, name, lt / B * math.pi, col)

def shot_split(d, img, lt, p):
    for i, (lab, lcol, name, fcol, cap) in enumerate(p["panels"]):
        y0 = 330 + i * 700
        d.rectangle([60 * SS, y0 * SS, 1020 * SS, (y0 + 640) * SS], fill=(18, 18, 22) if i == 0 else (16, 20, 18))
        label(d, 540, y0 + 70, lab, lcol, 46)
        figure(d, 470 if name not in ("sleep",) else 540, y0 + 580, 420, name, lt / B * math.pi, fcol)
        if cap: text(d, y0 + 620 - 520, cap, 40, lcol) if False else None
    if "time" in p:
        text(d, 270, p["time"], 64, WHITE, 1.0, punch=max(0, 1 - lt / 0.15))

def shot_counter(d, img, lt, p):
    n0, n1, fmt = p["n0"], p["n1"], p["fmt"]
    k = ease(lt / (p["beats"] * B * 0.9))
    v = n0 + (n1 - n0) * k
    text(d, 560, fmt.format(int(v)), 130, p.get("col", GREEN), 1.0)
    if p.get("sub"): text(d, 690, p["sub"], 46, GREY)
    bw = 760; d.rectangle([160 * SS, 760 * SS, (160 + bw) * SS, 772 * SS], fill=(40, 40, 46))
    d.rectangle([160 * SS, 760 * SS, (160 + bw * k) * SS, 772 * SS], fill=p.get("col", GREEN))
    figure(d, 540, 1480, 420, p["fig"], lt / B * math.pi * (2 if p["fig"] == "run" else 1), WHITE)

def shot_duo(d, img, lt, p):
    """two figures side by side with labels (crowd/you style)."""
    for (x, name, lab, col) in p["figs"]:
        figure(d, x, 1420, 430, name, lt / B * math.pi + x, WHITE if col != DIM else DIM)
        if lab: label(d, x, 900, lab, col, 44)
    for i, (s, size, col, at) in enumerate(p.get("lines", [])):
        if lt >= at * B: text(d, 400 + i * size * 1.25, s, size, col, 1.0 if at == 0 else ease((lt - at * B) / 0.12))

KINDS = {"text": shot_text, "split": shot_split, "counter": shot_counter, "duo": shot_duo}

class Edit:
    def __init__(s, shots, end_tag="@stick.lessons"):
        s.shots = sorted(shots, key=lambda x: x[0]); s.tag = end_tag
    def frame(s, t):
        beat = t / B
        cur = None
        for sh in s.shots:
            if sh[0] <= beat < sh[0] + sh[1]: cur = sh
        if cur is None: cur = s.shots[-1]
        b0, nb, kind, p = cur
        img = background(p.get("bg", "plain")); d = ImageDraw.Draw(img)
        lt = t - b0 * B; p = dict(p, beats=nb)
        KINDS[kind](d, img, lt, p)
        # drop flash + zoom pulse
        img = img.resize((W, H), Image.LANCZOS)
        fl = 0.0
        if DROP * B <= t < DROP * B + 0.25: fl = 1 - (t - DROP * B) / 0.25
        if p.get("flash_each") and (t % B) < 0.08: fl = max(fl, 0.35)
        if fl > 0: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), fl * 0.85)
        z = 1 + 0.025 * max(0, 1 - (t % B) / 0.12) * (1 if beat >= DROP else 0.4)
        if z > 1.001:
            cw, ch = int(W / z), int(H / z)
            img = img.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        dr = ImageDraw.Draw(img)
        dr.text((540, 1850), s.tag, font=ImageFont.truetype(FD + "Inter-SemiBold.otf", 26), fill=(80, 80, 88), anchor="mm")
        return img

# ======================= the edits =======================
G, R, Wt = GREEN, RED, WHITE
def L(s, size=110, col=Wt, at=0): return (s, size, col, at)
EDITS = {}

# 1) scrolling vs building
EDITS["scroll_build"] = Edit([
    (0, 8, "text", dict(lines=[L("SAME 24 HOURS.", 120), L("DIFFERENT LIFE.", 120, G, 3)], y=700, fig=("walk", Wt))),
    (8, 4, "split", dict(time="11:47 PM", panels=[("HIM", GREY, "phone", Wt, None), ("YOU", G, "desk", Wt, None)])),
    (12, 4, "split", dict(time="5:30 AM", panels=[("HIM", GREY, "sleep", Wt, None), ("YOU", G, "run", Wt, None)])),
    (16, 4, "split", dict(time="SATURDAY", panels=[("HIM", GREY, "phone", Wt, None), ("YOU", G, "read", Wt, None)])),
    (20, 4, "split", dict(time="SUNDAY", panels=[("HIM", GREY, "sleep", Wt, None), ("YOU", G, "lift", Wt, None)])),
    (24, 4, "text", dict(lines=[L("NOBODY SEES IT.", 110)], fig=("desk", Wt))),
    (28, 1, "text", dict(lines=[L("3", 300, G)])), (29, 1, "text", dict(lines=[L("2", 300, G)])),
    (30, 1, "text", dict(lines=[L("1", 300, G)])), (31, 1, "text", dict(lines=[L("…", 300, Wt)])),
    (32, 8, "counter", dict(n0=1, n1=365, fmt="DAY {}", sub="1 HOUR A DAY. NO EXCUSES.", fig="desk", bg="green")),
    (40, 4, "duo", dict(figs=[(300, "sad", "HIM", GREY), (780, "cheer", "YOU", G)], lines=[L("1 YEAR LATER.", 100)], bg="green")),
    (44, 4, "text", dict(lines=[L("365 HOURS", 120, G), L("OF BUILDING.", 120, Wt, 1)], flash_each=True)),
    (48, 4, "text", dict(lines=[L("VS.", 90, GREY), L("365 HOURS", 120, R, 1), L("OF SCROLLING.", 120, Wt, 2)], flash_each=True)),
    (52, 4, "text", dict(lines=[L("SAME TIME.", 120), L("DIFFERENT LIFE.", 120, G, 2)], bg="green")),
    (56, 8, "text", dict(lines=[L("WHICH ONE", 110), L("ARE YOU?", 130, G, 1)], fig=("cheer", Wt), bg="green", punch=0.5)),
])

# 2) excuses vs results
EDITS["excuses"] = Edit([
    (0, 8, "text", dict(lines=[L("EXCUSES", 150, R), L("OR", 80, GREY, 1), L("RESULTS?", 150, G, 2)], y=760)),
    (8, 3, "text", dict(lines=[L("\"I'M TIRED.\"", 120, R)], fig=("phone", Wt))),
    (11, 3, "text", dict(lines=[L("\"TOMORROW.\"", 120, R)], fig=("sleep", Wt))),
    (14, 3, "text", dict(lines=[L("\"NO TIME.\"", 120, R)], fig=("phone", Wt))),
    (17, 3, "text", dict(lines=[L("\"IT'S MONDAY.\"", 110, R)], fig=("sad", Wt))),
    (20, 2, "text", dict(lines=[L("\"TOO COLD.\"", 120, R)], fig=("sleep", Wt))),
    (22, 2, "text", dict(lines=[L("\"TOO LATE.\"", 120, R)], fig=("sad", Wt))),
    (24, 4, "text", dict(lines=[L("EXCUSES FEEL", 100), L("GOOD TODAY.", 100, R, 1)], bg="red")),
    (28, 4, "text", dict(lines=[L("RESULTS FEEL", 100), L("GOOD FOREVER.", 100, G, 2)])),
    (32, 2, "text", dict(lines=[L("WAKE UP.", 140, G)], fig=("cheer", Wt), bg="green")),
    (34, 2, "text", dict(lines=[L("SHOW UP.", 140, G)], fig=("run", Wt), bg="green")),
    (36, 2, "text", dict(lines=[L("LOCK IN.", 140, G)], fig=("desk", Wt), bg="green")),
    (38, 2, "text", dict(lines=[L("REPEAT.", 140, G)], fig=("lift", Wt), bg="green")),
    (40, 8, "counter", dict(n0=1, n1=365, fmt="DAY {}", sub="NO DAYS OFF FROM YOURSELF.", fig="lift", bg="green")),
    (48, 4, "duo", dict(figs=[(300, "phone", "EXCUSES", R), (780, "cheer", "RESULTS", G)], lines=[L("YOU CAN'T HAVE BOTH.", 80)])),
    (52, 4, "text", dict(lines=[L("PICK ONE.", 150, G)], flash_each=True, bg="green")),
    (56, 8, "text", dict(lines=[L("WHAT'S YOUR", 100), L("EXCUSE TODAY?", 110, R, 1)], fig=("sad", Wt), punch=0.5)),
])

# 3) they laughed. he kept going.
EDITS["kept_going"] = Edit([
    (0, 8, "duo", dict(figs=[(210, "laugh", None, DIM), (390, "laugh", None, DIM), (760, "run", "HIM", G)],
                       lines=[L("DAY 1:", 90, GREY), L("THEY LAUGHED.", 120)])),
    (8, 4, "text", dict(lines=[L("\"YOU'LL QUIT", 100), L("IN A WEEK.\"", 100, R, 1)], fig=("run", Wt))),
    (12, 4, "duo", dict(figs=[(270, "phone", None, DIM), (760, "run", "HIM", G)], lines=[L("DAY 30:", 90, GREY), L("STILL RUNNING.", 110)])),
    (16, 4, "duo", dict(figs=[(270, "sleep", None, DIM), (760, "lift", "HIM", G)], lines=[L("DAY 90:", 90, GREY), L("NOBODY WATCHING.", 100)])),
    (20, 4, "text", dict(lines=[L("RAIN.", 120, GREY), L("COLD.", 120, GREY, 1), L("TIRED.", 120, GREY, 2)], fig=("run", Wt))),
    (24, 4, "text", dict(lines=[L("HE KEPT", 120), L("GOING.", 140, G, 2)], fig=("run", Wt))),
    (28, 4, "text", dict(lines=[L("DAY 365:", 120, G)], punch=1.5)),
    (32, 8, "counter", dict(n0=1, n1=365, fmt="DAY {}", sub="EVERY. SINGLE. DAY.", fig="run", bg="green")),
    (40, 4, "duo", dict(figs=[(240, "sad", None, DIM), (420, "sad", None, DIM), (760, "cheer", "HIM", G)],
                        lines=[L("THEY STOPPED", 100), L("LAUGHING.", 120, G)], bg="green")),
    (44, 4, "text", dict(lines=[L("NOW THEY ASK:", 100), L("\"HOW?\"", 160, G, 1)], flash_each=True)),
    (48, 8, "text", dict(lines=[L("DON'T STOP", 120), L("BECAUSE THEY", 100, Wt, 1), L("LAUGH.", 140, G, 2)], bg="green")),
    (56, 8, "text", dict(lines=[L("WHAT ARE YOU", 100), L("STARTING?", 130, G, 1)], fig=("run", Wt), punch=0.5)),
])

if __name__ == "__main__":
    e = EDITS[sys.argv[1]]
    if sys.argv[2] == "still":
        ims = [e.frame(float(t)) for t in sys.argv[3:]]
        sheet = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): sheet.paste(im.resize((360, 640)), (i * 360, 0))
        sheet.save(f"chk_{sys.argv[1]}.png")
    else:
        out = sys.argv[3]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-an", out], stdin=subprocess.PIPE)
        for n in range(int(DUR * FPS)): p.stdin.write(e.frame(n / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
