import sys, math, wave, subprocess
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "money"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import fnt, tracked, with_alpha, ease, WHITE, GREY, DIM, GREEN, RED, W, H, FPS, figure_sprite, BILL, money

DUR = 25.0
AMBER = (240, 180, 60)
COLS = [180, 540, 900]
NAMES = ["GAMBLER", "TRADER", "INVESTOR"]
COLORS = [RED, AMBER, GREEN]
CH_T, CH_B, CH_W = 560, 770, 300
DESK_Y = 1120
T0, T1 = 1.8, 15.0   # chart drawing window (age 18 -> 65)
YRS = 47
START = 5000
FINAL_INV = START * 1.07 ** YRS
FINAL_TRD = START * 1.03 ** YRS

# ---- price paths (value in $) as function of u in [0,1] ----
rng = np.random.default_rng(4)
N = 400
u = np.linspace(0, 1, N)
yr = u * YRS
# gambler: x3 by ~age 19.5, wiped out by ~age 21
gam = np.where(yr < 1.5, START * (1 + 2 * (yr / 1.5) ** 1.5), 0.0)
cr = (yr >= 1.5) & (yr < 3.0)
gam[cr] = 15000 * (1 - ((yr[cr] - 1.5) / 1.5) ** 0.6)
gam += np.where(yr < 3.0, rng.normal(0, 250, N), 0); gam = np.clip(gam, 0, None); gam[yr >= 3.0] = 0; gam[0] = START
# trader: hot start (~$11k at age 20), then fees/mistakes -> ~3%/yr long run
base = START * 1.03 ** yr
hot = 6000 * np.exp(-((yr - 2.0) / 1.3) ** 2)
noise = np.cumsum(rng.normal(0, 1, N)); noise -= np.linspace(0, noise[-1], N)
trd = base + hot + 0.08 * base * np.sin(yr * 2.3) + 0.06 * base * noise / np.abs(noise).max()
trd[0] = START; trd[-1] = FINAL_TRD
# investor: steady 7%, with two crashes
inv = START * 1.07 ** yr
for c, d in ((0.45, 0.22), (0.78, 0.18)):
    inv = inv * (1 - d * np.exp(-((u - c) / 0.025) ** 2))
inv = inv * (1 + rng.normal(0, 0.01, N)); inv[0] = START; inv[-1] = FINAL_INV
PATHS = [gam, trd, inv]

SLOW = 4.0  # seconds for the first 3 years
def u_of_t(t):
    if t < T0: return (t - T0) / (T1 - T0)
    if t < T0 + SLOW: return 3.0 * (t - T0) / SLOW / YRS
    return min(1.0, (3.0 + (YRS - 3.0) * (t - T0 - SLOW) / (T1 - T0 - SLOW)) / YRS) if t < T1 else 1.0 + (t - T1)

def at(arr, uu):
    x = max(0, min(1, uu)) * (N - 1); i = int(x)
    if i >= N - 1: return arr[-1]
    f = x - i; return arr[i] * (1 - f) + arr[i + 1] * f

def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.full((H, W), 12.0, np.float32)
    for cx in COLS:
        # light cone from lamp at (cx, 430)
        dy = yy - 440; spread = 60 + dy * 0.42
        cone = np.clip(1 - np.abs(xx - cx) / np.maximum(spread, 1), 0, 1) * (dy > 0) * np.clip(1 - dy / 900, 0, 1)
        base += 22 * cone ** 1.2
    base[1150:] *= 0.75
    im = Image.fromarray(np.clip(np.stack([base, base * 0.98, base * 0.95], -1), 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 1150, W, 1156], fill=(30, 29, 28))
    for i, cx in enumerate(COLS):
        dr.polygon([(cx - 50, 440), (cx + 50, 440), (cx + 28, 418), (cx - 28, 418)], fill=(36, 36, 40), outline=(10, 10, 12))
        dr.line([cx, 360, cx, 418], fill=(36, 36, 40), width=4)
        dr.ellipse([cx - 22, 432, cx + 22, 450], fill=(235, 230, 210))
        # chart frame
        dr.rounded_rectangle([cx - CH_W / 2 - 6, CH_T - 6, cx + CH_W / 2 + 6, CH_B + 6], 8, fill=(10, 10, 12))
        dr.rounded_rectangle([cx - CH_W / 2, CH_T, cx + CH_W / 2, CH_B], 6, fill=(22, 22, 26))
        for k in range(1, 4):
            y = CH_T + k * (CH_B - CH_T) / 4
            dr.line([cx - CH_W / 2 + 8, y, cx + CH_W / 2 - 8, y], fill=(34, 34, 40), width=1)
        # desk
        dr.rectangle([cx - 140, DESK_Y - 4, cx + 140, DESK_Y + 26], fill=(10, 10, 12))
        dr.rectangle([cx - 136, DESK_Y, cx + 136, DESK_Y + 22], fill=(58, 52, 46))
        dr.rectangle([cx - 136, DESK_Y + 22, cx + 136, DESK_Y + 30], fill=(40, 36, 32))
        for lx in (cx - 120, cx + 108):
            dr.rectangle([lx - 2, DESK_Y + 26, lx + 14, 1152], fill=(10, 10, 12))
            dr.rectangle([lx + 2, DESK_Y + 28, lx + 10, 1152], fill=(48, 43, 38))
    return im
BG = make_bg()

def chart(dr, img, i, uu):
    cx = COLS[i]; arr = PATHS[i]; col = COLORS[i]
    lo, hi = [(0, 16000), (0, 24000), (0, 126000)][i]
    x0 = cx - CH_W / 2 + 14; wdt = CH_W - 28
    n = min(N, max(2, int(min(1, uu) * (N - 1)) + 1))
    pts = [(x0 + wdt * k / (N - 1), CH_B - 12 - (CH_B - CH_T - 24) * (arr[k] - lo) / (hi - lo)) for k in range(n)]
    if i == 2 and n > 2:
        poly = pts + [(pts[-1][0], CH_B - 6), (pts[0][0], CH_B - 6)]
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(poly, fill=(57, 229, 140, 40))
        img.alpha_composite(lay)
        dr = ImageDraw.Draw(img)
    dr.line(pts, fill=(10, 10, 12), width=9, joint="curve")
    dr.line(pts, fill=col, width=5, joint="curve")
    hx, hy = pts[-1]
    dr.ellipse([hx - 8, hy - 8, hx + 8, hy + 8], fill=col, outline=(10, 10, 12), width=3)
    return dr

def laptop(dr, cx, col, flick):
    dr.polygon([(cx + 30, DESK_Y), (cx + 120, DESK_Y), (cx + 112, DESK_Y - 70), (cx + 40, DESK_Y - 70)], fill=(10, 10, 12))
    c = tuple(int(v * (0.35 + 0.25 * flick)) for v in col)
    dr.polygon([(cx + 38, DESK_Y - 6), (cx + 113, DESK_Y - 6), (cx + 106, DESK_Y - 64), (cx + 45, DESK_Y - 64)], fill=c)
    dr.rectangle([cx + 20, DESK_Y - 6, cx + 132, DESK_Y], fill=(10, 10, 12))

SMALL_BILL = BILL.resize((86, 38), Image.LANCZOS)

CAPTIONS = [
    # (t0, t1, y, text, size, colour, weight)  -- t0 = 0 means visible from frame 1
    (0.0, 99, 190, "$5,000 AT 18.", 72, WHITE, "k"),
    (0.0, 99, 282, "WHO'S RICHEST AT 65?", 38, GREEN, "s"),
    (3.6, 6.4, 1290, "THE TRADER LAUGHED AT HIM.", 36, WHITE, "s"),
    (7.6, 10.6, 1290, "MARKET CRASHED. HE DIDN'T SELL.", 36, WHITE, "s"),
    (11.0, 15.0, 1290, "THE TRADER KEPT PAYING FEES.", 36, WHITE, "s"),
    (15.4, 99, 1290, "AGE 65.", 40, WHITE, "s"),
    (16.6, 19.4, 1360, "AND THE INVESTOR?", 40, GREY, "s"),
    (20.4, 99, 1360, "HE NEVER CHECKED THE PRICE.", 40, GREEN, "s"),
    (22.4, 99, 1450, "WHICH ONE ARE YOU?", 62, WHITE, "k"),
]
HIDE_INV = 0.62   # investor number hidden from here ...
REVEAL = 19.4     # ... until the reveal

def render(t):
    img = BG.copy().convert("RGBA"); dr = ImageDraw.Draw(img)
    for t0, t1, y, text, size, col, wt in CAPTIONS:
        if t0 <= t < t1:
            a = 1.0 if t0 == 0 else min(1, (t - t0) / 0.25, (t1 - t) / 0.3)
            tracked(dr, (540, y), text, fnt(wt, size), with_alpha(col, a) + (255,), track=0.1, anchor="c", reveal=None if t0 == 0 else min(len(text), int((t - t0) * 40) + 1))
    uu = u_of_t(t)
    age = 18 + min(YRS, max(0, int(max(0, uu) * YRS)))
    tracked(dr, (540, 350), f"AGE {age}", fnt("s", 28), GREY + (255,), track=0.18, anchor="c")
    for i, cx in enumerate(COLS):
        lab = NAMES[i]; lf = fnt("s", 22)
        wdt = tracked(ImageDraw.Draw(Image.new("L", (1, 1))), (0, 0), lab, lf, 0, track=0.16)
        dr.rounded_rectangle([cx - wdt / 2 - 14, 482, cx + wdt / 2 + 14, 520], 6, fill=(10, 10, 12), outline=COLORS[i], width=2)
        tracked(dr, (cx, 488), lab, lf, COLORS[i] + (255,), track=0.16, anchor="c")
        if t >= T0:
            dr = chart(dr, img, i, uu)
        v = at(PATHS[i], uu) if t >= T0 else START
        if uu >= 1: v = PATHS[i][-1]
        vt = money(v)
        col = COLORS[i] if (i != 0 or v > 0) else RED
        if i == 2 and uu >= HIDE_INV and t < REVEAL:
            vt = "$???"; col = GREY
        size = 48
        if i == 2 and t >= REVEAL:
            k = ease((t - REVEAL) / 0.35); size = int(48 + 14 * k * (1 + 0.25 * math.exp(-(t - REVEAL) * 6)))
        dr.text((cx, 810), vt, font=fnt("k" if size > 48 else "b", size), fill=col + (255,), anchor="mt")
        if uu >= 1 and (i != 2 or t >= REVEAL):
            pct = (v / START - 1) * 100
            tracked(dr, (cx, 885), f"{pct:+,.0f}%", fnt("s", 24), COLORS[i] + (255,), track=0.1, anchor="c")
    # figures
    bob = 3 * math.sin(t * 2.2)
    fin = ease((t - REVEAL) / 0.8)
    if fin > 0:
        lay = Image.new("L", (W, H), 0)
        ImageDraw.Draw(lay).ellipse([COLS[2] - 220, 820, COLS[2] + 220, 1200], fill=int(90 * fin))
        lay = lay.filter(ImageFilter.GaussianBlur(70))
        img = Image.composite(Image.new("RGBA", (W, H), GREEN + (255,)), img, lay.point(lambda v: int(v * 0.45)))
        # redraw investor figure on top of glow is not necessary; glow is subtle
    dr = ImageDraw.Draw(img)
    for i, cx in enumerate(COLS):
        k = dict()
        if i == 0:
            rise = ease(uu / 0.02) * (1 - ease((uu - 0.032) / 0.01))
            k = dict(rai=0, sad=ease((uu - 0.05) / 0.03), cheer=rise, bob=bob + rise * 6 * math.sin(t * 9))
        elif i == 1:
            busy = 1 if 0 < uu < 1 else 0
            gloat = 1 if 3.6 < t < 6.4 else 0
            k = dict(rai=busy * (1 - gloat) * (0.5 + 0.5 * math.sin(t * 7)), sad=fin * 0.55, cheer=gloat * 0.9, bob=bob + busy * 3 * math.sin(t * 11))
        else:
            k = dict(rai=0, sad=0, cheer=fin, bob=bob * 0.7)
        fg = figure_sprite(round(k["rai"], 2), round(k["sad"], 2), round(k["cheer"], 2), round(k["bob"], 1)).resize((240, 288), Image.LANCZOS)
        img.alpha_composite(fg, (int(cx - 60 - fg.width / 2), int(DESK_Y + 125 - fg.height)))
    dr = ImageDraw.Draw(img)
    for i, cx in enumerate(COLS):
        dr.rectangle([cx - 140, DESK_Y - 4, cx + 140, DESK_Y + 26], fill=(10, 10, 12))
        dr.rectangle([cx - 136, DESK_Y, cx + 136, DESK_Y + 22], fill=(58, 52, 46))
        laptop(dr, cx, COLORS[i], 0.5 + 0.5 * math.sin(t * (9 if i == 1 else 2)))
    # gambler: money flying during rise
    if T0 < t:
        for j in range(8):
            ph = (t * 0.9 + j / 8) % 1
            st = T0 + j * 0.2
            if st < t < T0 + 2.0:
                x = COLS[0] - 60 + (j - 4) * 22 + math.sin(ph * 6 + j) * 40
                y = DESK_Y - 160 - ph * 380
                b = SMALL_BILL.rotate((j * 47 + t * 120) % 360, expand=True)
                b.putalpha(b.split()[3].point(lambda v: int(v * (1 - ph))))
                img.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2)))
    # crash flash
    dr = ImageDraw.Draw(img)
    tc = T0 + 4.05
    if tc < t < tc + 2.2:
        a = 1 - (t - tc) / 2.2
        tracked(dr, (COLS[0], 905), "-100%", fnt("k", 46), with_alpha(RED, a) + (255,), track=0.05, anchor="c")
    tp = T0 + 1.2
    if tp < t < tp + 1.2:
        a = min(1, (t - tp) / 0.15) * (1 - max(0, t - tp - 0.9) / 0.3)
        tracked(dr, (COLS[0], 905), "+200%!", fnt("k", 46), with_alpha(GREEN, a) + (255,), track=0.05, anchor="c")
    if 3.6 < t < 6.4:
        a = min(1, (t - 3.6) / 0.2, (6.4 - t) / 0.3)
        tracked(dr, (COLS[1], 905), "+120%!", fnt("k", 46), with_alpha(AMBER, a) + (255,), track=0.05, anchor="c")
    img = img.convert("RGB")
    if t > 18.6:
        d2 = ImageDraw.Draw(img); a = min(1, (t - 18.6) / 0.5)
        tracked(d2, (540, 1560), "ILLUSTRATION ONLY. 7% VS 3% AVG. RETURN ASSUMED. NOT FINANCIAL ADVICE.", fnt("m", 18), with_alpha(DIM, a), track=0.08, anchor="c")
    return img   # no fade in/out: frame 1 is the hook, last frame loops back

def t_of_age(y):
    return T0 + SLOW * y / 3 if y <= 3 else T0 + SLOW + (T1 - T0 - SLOW) * (y - 3) / (YRS - 3)

def audio(path):
    SR = 44100; n = int(SR * DUR); tt = np.arange(n) / SR; out = np.zeros(n)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * tt)
    for f, a in ((55, .09), (82.4, .05), (110, .03)): out += a * lfo * np.sin(2 * np.pi * f * tt)
    def add(t0, sig):
        i = int(t0 * SR); j = min(n, i + len(sig)); out[i:j] += sig[:j - i]
    def tone(f, d, a, dec):
        x = np.arange(int(SR * d)) / SR; return a * np.sin(2 * np.pi * f * x) * np.exp(-x * dec)
    for y in range(1, 48, 2): add(t_of_age(y), tone(1400, 0.08, 0.05, 40))
    # rising tone during gambler pump, crash thud
    i0, i1 = int((T0 + 0.1) * SR), int((T0 + 2.0) * SR); x = np.arange(i1 - i0) / SR; L = x[-1]
    ph = 2 * np.pi * np.cumsum(200 + 400 * (x / L)) / SR; out[i0:i1] += 0.06 * (x / L) * np.sin(ph)
    x = np.arange(int(SR * 1.6)) / SR; add(T0 + 4.05, 0.5 * np.sin(2 * np.pi * (60 - 25 * x) * x) * np.exp(-x * 2.5))
    for t0, base in ((15.4, 392), (16.6, 440), (REVEAL, 587), (22.4, 494)):
        for mm, a in ((1, .1), (1.5, .06), (2, .04)): add(t0, tone(base * mm, 3.0, a, 1.4))
    out *= np.minimum(1, (DUR - tt) / 0.4); out = out / np.max(np.abs(out)) * 0.8
    st = (np.stack([out, out], 1) * 32767).astype(np.int16)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ims = [render(float(x)) for x in sys.argv[2:]]
        s = Image.new("RGB", (1080 * len(ims), 1920))
        for i, im in enumerate(ims): s.paste(im, (i * 1080, 0))
        s.resize((360 * len(ims), 640)).save("chk3.png")
    elif sys.argv[1] == "audio": audio("gti3.wav")
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(round(t0 * FPS), round(t1 * FPS)): p.stdin.write(render(n / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
