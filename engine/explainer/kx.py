"""Stick Lessons – generic kinetic explainer engine (black, minimal, green accent).
A video = list of scenes. Each scene: sub (narration text shown at bottom), d (seconds, optional),
els (list of element tuples). Durations can later be replaced by voice-segment timings.
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(n, s):
    k = (n, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(F + n, s)
    return _fc[k]
LIGHT = lambda s: font("Inter-Light.otf", s)
MED = lambda s: font("Inter-Medium.otf", s)
SEMI = lambda s: font("Inter-SemiBold.otf", s)
BOLD = lambda s: font("Inter-Bold.otf", s)

WHITE = (245, 245, 245); GREY = (160, 160, 165); DARK = (42, 42, 46)
GREEN = (57, 229, 140); RED = (235, 72, 72); GOLD = (240, 196, 90)

def ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def sc(c, a): return tuple(int(v * a) for v in c)
def tc(d, y, s, f, fill, x=540):
    w = d.textlength(s, font=f); d.text((x - w / 2, y), s, font=f, fill=fill)

def wrap(d, s, f, maxw):
    lines = [""]
    for wd in s.split():
        if d.textlength((lines[-1] + " " + wd).strip(), font=f) > maxw: lines.append(wd)
        else: lines[-1] = (lines[-1] + " " + wd).strip()
    return lines

# ---------------- elements ----------------
# every element: fn(d, img, lt, sd, a, **kw) ; lt = time inside scene, sd = scene duration, a = scene alpha

def pill(d, img, lt, sd, a, text, y=330, filled=False, col=None, size=40, at=0.0, strike_at=None):
    al = a * ease((lt - at) / 0.35)
    if al <= 0: return
    col = col or (235, 235, 235)
    f = MED(size); w = d.textlength(text, font=f)
    box = [540 - w / 2 - 34, y - 8, 540 + w / 2 + 34, y + size + 16]
    if filled:
        d.rounded_rectangle(box, 30, fill=sc(col, al)); d.text((540 - w / 2, y), text, font=f, fill=(0, 0, 0))
    else:
        d.rounded_rectangle(box, 30, outline=sc(col, al), width=3); d.text((540 - w / 2, y), text, font=f, fill=sc(col, al))
    if strike_at is not None:
        s = ease((lt - strike_at) / 0.5)
        if s > 0:
            ym = (box[1] + box[3]) / 2
            d.line([box[0] + 8, ym, box[0] + 8 + (box[2] - box[0] - 16) * s, ym], fill=sc(RED, al), width=5)

def head(d, img, lt, sd, a, lines, y=430, size=74, at=0.0, gap=1.18, stagger=0.25, font_fn=None):
    """lines: list of (text, color)"""
    ff = font_fn or SEMI
    for k, (s, c) in enumerate(lines):
        t0 = at + k * stagger
        al = a * ease((lt - t0) / 0.35)
        if al <= 0: continue
        dy = int(26 * (1 - ease((lt - t0) / 0.4)))
        tc(d, y + k * size * gap + dy, s, ff(size), sc(c, al))

def big(d, img, lt, sd, a, num, unit=None, col=WHITE, y=760, size=170, at=0.0, pop=True):
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    s = size
    if pop:
        p = ease((lt - at) / 0.35); s = int(size * (0.86 + 0.14 * p))
    tc(d, y + (size - s) // 2, num, LIGHT(s), sc(col, al))
    if unit: tc(d, y + size + 30, unit, SEMI(38), sc(GREY, al))

def count(d, img, lt, sd, a, v0, v1, fmt="${:,.0f}", unit=None, col=WHITE, y=760, size=170, at=0.0, dur=None):
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    dur = dur or max(0.8, sd - at - 1.0)
    p = ease((lt - at) / dur)
    v = v0 + (v1 - v0) * p
    tc(d, y, fmt.format(v), LIGHT(size), sc(col, al))
    if unit: tc(d, y + size + 30, unit, SEMI(38), sc(GREY, al))

def bars(d, img, lt, sd, a, items, y0=700, h=90, gap=70, maxv=None, at=0.0, stagger=0.5, grow=1.0):
    """items: (label, value, color, valuetext)"""
    maxv = maxv or max(v for _, v, _, _ in items)
    for k, (lab, v, c, vt) in enumerate(items):
        t0 = at + k * stagger
        al = a * ease((lt - t0) / 0.3)
        if al <= 0: continue
        y = y0 + k * (h + gap + 50)
        d.text((140, y), lab, font=SEMI(38), fill=sc(GREY, al))
        L = 800 * v / maxv * ease((lt - t0) / grow)
        d.rounded_rectangle([140, y + 56, 140 + max(L, 8), y + 56 + h], 14, fill=sc(c, al))
        f = SEMI(46)
        tw = d.textlength(vt, font=f)
        tx = 140 + L - tw - 22 if L > tw + 44 else 140 + L + 20
        d.text((tx, y + 56 + (h - 52) / 2), vt, font=f, fill=sc((0, 0, 0) if L > tw + 44 else c, al))

def curve(d, img, lt, sd, a, vals, col=GREEN, x0=170, x1=910, yb=1250, hgt=560, at=0.0, dur=None, labels=None, marks=None):
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    dur = dur or max(1.0, sd - at - 0.8)
    p = ease((lt - at) / dur)
    n = len(vals); vmax = max(vals)
    k = max(2, int(n * p))
    pts = [(x0 + (x1 - x0) * i / (n - 1), yb - hgt * vals[i] / vmax) for i in range(k)]
    d.line([x0, yb, x1, yb], fill=sc((90, 90, 95), al), width=3)
    d.line(pts, fill=sc(col, al), width=7, joint="curve")
    ex, ey = pts[-1]; d.ellipse([ex - 12, ey - 12, ex + 12, ey + 12], fill=sc(col, al))
    if marks:  # (index, text)
        for i, s in marks:
            if i < k:
                x = x0 + (x1 - x0) * i / (n - 1); y = yb - hgt * vals[i] / vmax
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=sc(WHITE, al))
                f = SEMI(32); w = d.textlength(s, font=f)
                d.text((min(max(x - w - 18, 60), 1020 - w), y - 52), s, font=f, fill=sc(WHITE, al))
    if labels:
        f = MED(30)
        d.text((x0, yb + 18), labels[0], font=f, fill=sc(GREY, al))
        w = d.textlength(labels[1], font=f); d.text((x1 - w, yb + 18), labels[1], font=f, fill=sc(GREY, al))

def listing(d, img, lt, sd, a, items, active, y0=560, step=150, size=50):
    """numbered list; rows <= active visible, active one highlighted"""
    for k, s in enumerate(items):
        if k > active: break
        al = a * (1.0 if k < active else ease(lt / 0.35))
        c = GREEN if k == active else (120, 120, 125)
        y = y0 + k * step
        d.ellipse([120, y - 4, 200, y + 76], outline=sc(c, al), width=4)
        tc(d, y + 6, str(k + 1), SEMI(48), sc(c, al), x=160)
        d.text((240, y + 6), s, font=SEMI(size), fill=sc(WHITE if k == active else (150, 150, 155), al))

def cross(d, img, lt, sd, a, cx=540, cy=960, r=260, at=0.6, col=RED):
    s = ease((lt - at) / 0.4)
    if s <= 0: return
    d.line([cx - r, cy - r, cx - r + 2 * r * s, cy - r + 2 * r * s], fill=sc(col, a), width=10)
    d.line([cx + r, cy - r, cx + r - 2 * r * s, cy - r + 2 * r * s], fill=sc(col, a), width=10)

def check(d, img, lt, sd, a, cx=540, cy=960, r=120, at=0.3, col=GREEN):
    s = ease((lt - at) / 0.5)
    if s <= 0: return
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=sc(col, a), width=8)
    p1, p2, p3 = (cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)
    if s < .4:
        q = s / .4; d.line([p1, (p1[0] + (p2[0] - p1[0]) * q, p1[1] + (p2[1] - p1[1]) * q)], fill=sc(col, a), width=12)
    else:
        q = (s - .4) / .6; d.line([p1, p2, (p2[0] + (p3[0] - p2[0]) * q, p2[1] + (p3[1] - p2[1]) * q)], fill=sc(col, a), width=12, joint="curve")

def dots(d, img, lt, sd, a, n, nfill, cols=10, col=GREEN, y0=640, r=22, gapx=None, at=0.0, dur=None, col2=None, nfill2=0):
    """grid of n dots, fill count animates to nfill. optional second fill (col2) first nfill2 dots."""
    gapx = gapx or min(84, 860 // cols)
    dur = dur or max(0.8, sd - at - 1.0)
    p = ease((lt - at) / dur)
    m = int(round(nfill * p)); m2 = int(round(nfill2 * p))
    x0 = 540 - gapx * (cols - 1) / 2
    for i in range(n):
        x = x0 + (i % cols) * gapx; y = y0 + (i // cols) * gapx
        c = (col2 if i < m2 and col2 else (col if i < m else DARK))
        d.ellipse([x - r, y - r, x + r, y + r], fill=sc(c, a))

def figure(d, img, lt, sd, a, x=540, y=1300, s=1.0, pose="stand", col=WHITE, at=0.0, flip=False):
    """simple stick figure; y = feet."""
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    c = sc(col, al); w = max(3, int(7 * s))
    hr = 42 * s; neck = y - 250 * s; hip = y - 120 * s
    bob = 0
    if pose == "walk": bob = 6 * s * abs(math.sin(lt * 6))
    hy = neck - hr - bob
    d.ellipse([x - hr, hy - hr, x + hr, hy + hr], outline=c, width=w)
    d.line([x, neck - bob, x, hip - bob], fill=c, width=w)
    sh = neck + 28 * s - bob
    fl = -1 if flip else 1
    if pose == "arms_up":
        d.line([x, sh, x - 70 * s, sh - 90 * s], fill=c, width=w); d.line([x, sh, x + 70 * s, sh - 90 * s], fill=c, width=w)
    elif pose == "sad":
        d.line([x, sh, x - 40 * s, sh + 110 * s], fill=c, width=w); d.line([x, sh, x + 40 * s, sh + 110 * s], fill=c, width=w)
    elif pose == "point":
        d.line([x, sh, x + fl * 120 * s, sh - 20 * s], fill=c, width=w); d.line([x, sh, x - fl * 45 * s, sh + 100 * s], fill=c, width=w)
    elif pose == "hold":
        d.line([x, sh, x + fl * 75 * s, sh + 50 * s], fill=c, width=w); d.line([x, sh, x - fl * 45 * s, sh + 100 * s], fill=c, width=w)
    elif pose == "walk":
        sw_ = math.sin(lt * 6) * 50 * s
        d.line([x, sh, x + sw_, sh + 100 * s], fill=c, width=w); d.line([x, sh, x - sw_, sh + 100 * s], fill=c, width=w)
    else:
        d.line([x, sh, x - 50 * s, sh + 105 * s], fill=c, width=w); d.line([x, sh, x + 50 * s, sh + 105 * s], fill=c, width=w)
    if pose == "walk":
        sw_ = math.sin(lt * 6) * 55 * s
        d.line([x, hip - bob, x + sw_, y], fill=c, width=w); d.line([x, hip - bob, x - sw_, y], fill=c, width=w)
    else:
        d.line([x, hip, x - 45 * s, y], fill=c, width=w); d.line([x, hip, x + 45 * s, y], fill=c, width=w)
    if pose == "sad":  # small frown
        d.arc([x - 16 * s, hy + 8 * s, x + 16 * s, hy + 26 * s], 200, 340, fill=c, width=max(2, w - 3))
    elif pose in ("arms_up", "happy"):
        d.arc([x - 18 * s, hy - 6 * s, x + 18 * s, hy + 18 * s], 20, 160, fill=c, width=max(2, w - 3))

def icon(d, img, lt, sd, a, kind, cx=540, cy=960, s=1.0, col=WHITE, at=0.0):
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    c = sc(col, al); w = max(3, int(6 * s))
    if kind == "card":
        d.rounded_rectangle([cx - 210 * s, cy - 130 * s, cx + 210 * s, cy + 130 * s], int(26 * s), outline=c, width=w)
        d.rectangle([cx - 210 * s, cy - 70 * s, cx + 210 * s, cy - 25 * s], fill=c)
        d.rounded_rectangle([cx - 160 * s, cy + 20 * s, cx - 80 * s, cy + 75 * s], 8, outline=c, width=w)
    elif kind == "clock":
        r = 170 * s; d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=w)
        ang = lt * 2.4
        d.line([cx, cy, cx + r * .75 * math.sin(ang), cy - r * .75 * math.cos(ang)], fill=c, width=w)
        d.line([cx, cy, cx + r * .45 * math.sin(ang / 12), cy - r * .45 * math.cos(ang / 12)], fill=c, width=w + 2)
    elif kind == "bag":
        d.rounded_rectangle([cx - 150 * s, cy - 100 * s, cx + 150 * s, cy + 170 * s], int(18 * s), outline=c, width=w)
        d.arc([cx - 80 * s, cy - 190 * s, cx + 80 * s, cy - 20 * s], 180, 360, fill=c, width=w)
    elif kind == "gift":
        d.rectangle([cx - 160 * s, cy - 60 * s, cx + 160 * s, cy + 170 * s], outline=c, width=w)
        d.rectangle([cx - 185 * s, cy - 120 * s, cx + 185 * s, cy - 60 * s], outline=c, width=w)
        d.line([cx, cy - 120 * s, cx, cy + 170 * s], fill=c, width=w)
        d.ellipse([cx - 90 * s, cy - 190 * s, cx, cy - 120 * s], outline=c, width=w)
        d.ellipse([cx, cy - 190 * s, cx + 90 * s, cy - 120 * s], outline=c, width=w)
    elif kind == "car":
        d.rounded_rectangle([cx - 230 * s, cy - 40 * s, cx + 230 * s, cy + 70 * s], int(24 * s), outline=c, width=w)
        d.line([cx - 140 * s, cy - 40 * s, cx - 90 * s, cy - 120 * s, cx + 90 * s, cy - 120 * s, cx + 150 * s, cy - 40 * s], fill=c, width=w)
        for xx in (-130, 130):
            d.ellipse([cx + xx * s - 50 * s, cy + 30 * s, cx + xx * s + 50 * s, cy + 130 * s], fill=(0, 0, 0), outline=c, width=w)
    elif kind == "boot":
        d.line([cx - 110 * s, cy - 180 * s, cx - 110 * s, cy + 100 * s, cx + 170 * s, cy + 100 * s, cx + 170 * s, cy + 40 * s,
                cx + 40 * s, cy + 10 * s, cx + 20 * s, cy - 180 * s, cx - 110 * s, cy - 180 * s], fill=c, width=w, joint="curve")
    elif kind == "phone":
        d.rounded_rectangle([cx - 110 * s, cy - 210 * s, cx + 110 * s, cy + 210 * s], int(30 * s), outline=c, width=w)
        d.line([cx - 30 * s, cy + 175 * s, cx + 30 * s, cy + 175 * s], fill=c, width=w)
    elif kind == "lock":
        d.rounded_rectangle([cx - 140 * s, cy - 40 * s, cx + 140 * s, cy + 170 * s], int(20 * s), outline=c, width=w)
        d.arc([cx - 95 * s, cy - 180 * s, cx + 95 * s, cy + 10 * s], 180, 360, fill=c, width=w)
        d.line([cx - 95 * s, cy - 85 * s, cx - 95 * s, cy - 40 * s], fill=c, width=w); d.line([cx + 95 * s, cy - 85 * s, cx + 95 * s, cy - 40 * s], fill=c, width=w)
        d.ellipse([cx - 18 * s, cy + 40 * s, cx + 18 * s, cy + 76 * s], fill=c)

def text(d, img, lt, sd, a, s, y=900, size=56, col=WHITE, at=0.0, maxw=900, fn=None):
    al = a * ease((lt - at) / 0.35)
    if al <= 0: return
    f = (fn or SEMI)(size)
    for k, ln in enumerate(wrap(d, s, f, maxw)):
        tc(d, y + k * size * 1.25, ln, f, sc(col, al))

def tag(d, img, lt, sd, a, s, x, y, col=WHITE, size=40, at=0.0):
    al = a * ease((lt - at) / 0.3)
    if al <= 0: return
    tc(d, y, s, SEMI(size), sc(col, al), x=x)

def receipt(d, img, lt, sd, a, rows, total, y0=560, at=0.0, stagger=0.35, col=WHITE):
    """rows: (label, value text, color) ; total: (label, value, color)"""
    al0 = a * ease((lt - at) / 0.3)
    if al0 <= 0: return
    n = len(rows); hgt = 120 + n * 90 + 130
    d.rounded_rectangle([170, y0, 910, y0 + hgt], 20, outline=sc((90, 90, 95), al0), width=3)
    for k, (l, v, c) in enumerate(rows):
        al = a * ease((lt - at - 0.2 - k * stagger) / 0.3)
        if al <= 0: continue
        y = y0 + 60 + k * 90
        d.text((220, y), l, font=MED(42), fill=sc((200, 200, 205), al))
        f = SEMI(42); w = d.textlength(v, font=f); d.text((860 - w, y), v, font=f, fill=sc(c, al))
    al = a * ease((lt - at - 0.2 - n * stagger) / 0.3)
    if al > 0:
        y = y0 + 60 + n * 90 + 10
        d.line([210, y, 870, y], fill=sc((90, 90, 95), al), width=3)
        l, v, c = total
        d.text((220, y + 30), l, font=SEMI(46), fill=sc(WHITE, al))
        f = SEMI(52); w = d.textlength(v, font=f); d.text((860 - w, y + 26), v, font=f, fill=sc(c, al))

EL = dict(pill=pill, head=head, big=big, count=count, bars=bars, curve=curve, listing=listing, cross=cross, check=check,
          dots=dots, figure=figure, icon=icon, text=text, tag=tag, receipt=receipt)

# ---------------- video ----------------
SUB_Y = 1610

class Video:
    def __init__(self, scenes, tail=1.2, sub=True, timings=None):
        """timings: optional list of (start, end) per scene from a voice track"""
        self.sc = scenes; self.sub = sub
        t = 0.0; self.st = []
        for i, s in enumerate(scenes):
            if timings:
                a = timings[i][0] if i else 0.0
                b = timings[i + 1][0] if i + 1 < len(scenes) else timings[i][1] + tail
            else:
                dd = s.get("d") or max(2.4, len(s.get("sub", "").split()) / 2.7 + 1.1)
                a, b = t, t + dd
            self.st.append((a, b)); t = b
        self.dur = self.st[-1][1]

    def render(self, t):
        img = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(img)
        for i, s in enumerate(self.sc):
            a0, b0 = self.st[i]
            if not (a0 - 0.01 <= t < b0 + 0.25): continue
            lt = t - a0; sd = b0 - a0
            fi = 0.0 if i == 0 else 0.22
            a = 1.0 if fi == 0 else ease(lt / fi)
            if t > b0 - 0.05: a *= max(0.0, 1 - (t - (b0 - 0.05)) / 0.3)
            if i == len(self.sc) - 1: a = min(a, 1.0)
            if a <= 0: continue
            for e in s.get("els", []):
                kind, kw = e[0], (e[1] if len(e) > 1 else {})
                EL[kind](d, img, lt, sd, a, **kw)
            if self.sub and s.get("sub"):
                f = MED(42)
                al = a * ease(lt / 0.25) if i else a
                for k, ln in enumerate(wrap(d, s["sub"], f, 900)):
                    tc(d, SUB_Y + k * 56, ln, f, sc((225, 225, 225), al))
        return img

    def encode(self, t0, t1, out):
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(round(t0 * FPS), round(t1 * FPS)): p.stdin.write(self.render(n / FPS).tobytes())
        p.stdin.close(); return p.wait()

    def sheet(self, path, n=None):
        ts = [(a + b) / 2 + 0.3 for a, b in self.st]
        ims = [self.render(t) for t in ts]
        s = Image.new("RGB", (1080 * len(ims), 1920))
        for i, im in enumerate(ims): s.paste(im, (i * 1080, 0))
        s.resize((180 * len(ims), 320)).save(path)
