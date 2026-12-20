"""Stick Lessons – "Two roads" edit (crowd takes SAFE, YOU + BRO take RISK).
Silent export, cuts on a 150 BPM grid (beat = 0.4 s) for a hardstyle track added in TikTok.
usage: python3 road.py still t1 t2 ...   |   python3 road.py video t0 t1 out.mp4
"""
import math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SS = 1080, 1920, 30, 2
B = 0.4                      # one beat at 150 BPM
DUR = 64 * B                 # 25.6 s
FD = "/usr/share/fonts/opentype/inter/"
def F(s, w="Bold"): return ImageFont.truetype(FD + f"Inter-{w}.otf", int(s * SS))
F_LAB = F(30, "Black") if False else F(30)

BG0, BG1 = np.array([8, 8, 10]), np.array([30, 30, 34])
SUIT, SUIT_D, LEG, SKIN = (112, 112, 118), (82, 82, 88), (60, 60, 66), (236, 236, 238)
TIE, WHITE, GREEN = (220, 40, 40), (245, 245, 245), (57, 229, 140)

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def mix(c, f, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c, f))

# ---------- background ----------
_yy, _xx = np.mgrid[0:H * SS, 0:W * SS]
_r = np.sqrt(((_xx / SS - 540) / 900) ** 2 + ((_yy / SS - 700) / 1300) ** 2)
_BG = (BG1 * np.clip(1 - _r, 0, 1)[..., None] + BG0 * np.clip(_r, 0, 1)[..., None]).astype(np.uint8)
def background(): return Image.fromarray(_BG.copy())

# ---------- world (screen space at zoom 1) ----------
def _path(pts, it=4):
    P = np.array(pts, float)
    for _ in range(it):  # Chaikin smoothing
        Q = [P[0]]
        for p, q in zip(P[:-1], P[1:]): Q += [0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q]
        Q.append(P[-1]); P = np.array(Q)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    return P, L / L[-1]
SAFE = _path([(560, 2250), (548, 1600), (545, 1250), (610, 1000), (730, 700), (830, 400), (890, 60)])
RISK = _path([(545, 1250), (475, 1000), (365, 700), (275, 400), (225, 60)])
FORK_U = float(np.interp(1250, SAFE[0][::-1, 1], SAFE[1][::-1]))
def depth(y): return float(np.clip(0.28 + 0.72 * (y - 100) / 1800, 0.22, 1.3))
def road_pt(P, t, wbase, v=0.0):
    pts, u = P; t = min(1, max(0, t))
    p = np.array([np.interp(t, u, pts[:, 0]), np.interp(t, u, pts[:, 1])])
    t0, t1 = max(0, t - 0.01), min(1, t + 0.01)
    q = np.array([np.interp(t1, u, pts[:, 0]) - np.interp(t0, u, pts[:, 0]), np.interp(t1, u, pts[:, 1]) - np.interp(t0, u, pts[:, 1])])
    nrm = np.array([q[1], -q[0]]) / (np.hypot(*q) + 1e-9)    # +v = screen right when walking up
    return p + nrm * v * wbase * depth(p[1])

class Cam:
    def __init__(s, cx=540, cy=960, z=1.0): s.cx, s.cy, s.z = cx, cy, z
    def p(s, pt): return ((pt[0] - s.cx) * s.z + 540) * SS, ((pt[1] - s.cy) * s.z + 960) * SS

def road_poly(cam, P, wbase, t0=0, t1=1):
    L, R = [], []
    for t in np.linspace(t0, t1, 60):
        L.append(cam.p(road_pt(P, t, wbase, -0.5))); R.append(cam.p(road_pt(P, t, wbase, 0.5)))
    return L + R[::-1], L, R

# ---------- figures ----------
def fig(d, x, y, h, view="back", ph=0.0, walk=1.0, shade=1.0, look=0.0, tie=True, case=True,
        arm=None, nod=0.0, tie_off=None, case_off=None, tie_pull=0.0):
    """x,y = feet centre in render px, h = height in render px."""
    c = lambda col: mix(col, (14, 14, 16), 1 - shade)
    r = 0.13 * h; hy = y - h + r + nod * 0.05 * h
    sw = math.sin(ph) * walk
    tw, top, hip = 0.36 * h, y - h + 2.05 * r, y - 0.42 * h
    # legs
    for s in (-1, 1):
        fx = x + s * 0.075 * h + s * sw * 0.06 * h * (1 if view == "side" else 0.4)
        lift = max(0, s * sw) * 0.05 * h
        d.line([(x + s * 0.07 * h, hip), (fx, y - lift)], fill=c(LEG), width=max(1, int(0.085 * h)))
        d.ellipse([fx - 0.06 * h, y - lift - 0.03 * h, fx + 0.06 * h, y - lift + 0.03 * h], fill=c((25, 25, 28)))
    # arms (behind torso for back view drawn first)
    def arm_line(s, tgt):
        sx, sy = x + s * tw * 0.47, top + 0.05 * h
        d.line([(sx, sy), tgt], fill=c((38, 38, 42)), width=max(1, int(0.1 * h)))
        d.line([(sx, sy), tgt], fill=c((96, 96, 102)), width=max(1, int(0.075 * h)))
        d.ellipse([tgt[0] - 0.042 * h, tgt[1] - 0.042 * h, tgt[0] + 0.042 * h, tgt[1] + 0.042 * h], fill=c(SKIN))
    hands = {}
    for s in (-1, 1):
        a = arm(s) if arm else None
        hands[s] = a if a else (x + s * tw * 0.58 - s * sw * 0.0, hip + 0.02 * h + s * sw * 0.04 * h)
    # torso
    d.rounded_rectangle([x - tw / 2, top, x + tw / 2, hip + 0.04 * h], radius=0.09 * h, fill=c(SUIT))
    d.rectangle([x + tw * 0.22, top + 0.05 * h, x + tw / 2 - 0.01 * h, hip + 0.02 * h], fill=c(mix(SUIT, SUIT_D, 0.5)))
    if view == "front":
        d.polygon([(x - 0.08 * h, top), (x + 0.08 * h, top), (x, top + 0.2 * h)], fill=c(WHITE))
        if tie:
            tx = x + tie_pull * 0.12 * h
            d.polygon([(tx - 0.025 * h, top + 0.01 * h), (tx + 0.025 * h, top + 0.01 * h), (tx + 0.035 * h, top + 0.24 * h),
                       (tx, top + 0.28 * h), (tx - 0.035 * h, top + 0.24 * h)], fill=c(TIE))
        for k in (0.28, 0.36):
            d.ellipse([x - 0.012 * h, top + k * h, x + 0.012 * h, top + (k + 0.024) * h], fill=c((30, 30, 32)))
    for s in (-1, 1): arm_line(s, hands[s])
    # briefcase in right hand (screen right = +1)
    if case and case_off is None:
        hx, hy2 = hands[1]
        d.rounded_rectangle([hx - 0.02 * h, hy2 + 0.02 * h, hx + 0.17 * h, hy2 + 0.15 * h], radius=0.015 * h, fill=c((96, 96, 102)), outline=c((50, 50, 55)), width=max(1, int(0.008 * h)))
    # head
    d.ellipse([x - r, hy - r, x + r, hy + r], fill=c((205, 205, 210)))
    d.ellipse([x - r * 0.92, hy - r * 0.98, x + r * 0.8, hy + r * 0.78], fill=c(SKIN))
    d.ellipse([x - r * 0.55, hy - r * 0.75, x - r * 0.05, hy - r * 0.3], fill=c((252, 252, 252)))
    if view == "front":
        for s in (-1, 1):
            ex, ey = x + s * 0.32 * r + look * 0.28 * r, hy - 0.05 * r + nod * 0.25 * r
            d.ellipse([ex - 0.11 * r, ey - 0.15 * r, ex + 0.11 * r, ey + 0.15 * r], fill=(20, 20, 22))
    return hands

def label(d, x, y, text, k=1.0, alpha=1.0):
    if k <= 0.01: return
    f = F(30 * k)
    w = d.textlength(text, font=f); pw, ph = w + 26 * SS * k, 46 * SS * k
    col = mix((245, 245, 245), (20, 20, 22), 1 - alpha)
    d.rounded_rectangle([x - pw / 2, y - ph, x + pw / 2, y], radius=ph / 2, fill=col)
    d.polygon([(x - 8 * SS * k, y - 1), (x + 8 * SS * k, y - 1), (x, y + 10 * SS * k)], fill=col)
    d.text((x - w / 2, y - ph + 7 * SS * k), text, font=f, fill=(15, 15, 17))

def sign(d, cam, pt, sc, t):
    x, y = cam.p(pt); s = sc * cam.z * SS
    d.line([(x, y), (x, y - 140 * s)], fill=(150, 150, 155), width=max(1, int(6 * s)))
    for i, (txt, dirn, col) in enumerate((("RISK", -1, (230, 230, 235)), ("SAFE", 1, (230, 230, 235)))):
        by = y - 140 * s + i * 42 * s; f = F(22 * sc * cam.z)
        tw = d.textlength(txt, font=f); bw = tw + 30 * s
        x0 = x if dirn > 0 else x - bw
        pts = [(x0, by), (x0 + bw, by), (x0 + bw + 14 * s * dirn if dirn > 0 else x0 + bw, by + 17 * s), (x0 + bw, by + 34 * s), (x0, by + 34 * s)]
        if dirn < 0: pts = [(x0 + bw, by), (x0, by), (x0 - 14 * s, by + 17 * s), (x0, by + 34 * s), (x0 + bw, by + 34 * s)]
        d.polygon(pts, fill=col)
        d.text((x0 + 15 * s, by + 4 * s), txt, font=f, fill=(20, 20, 22))

# crowd: fixed lanes/rows on SAFE road, moving forward
rng = np.random.default_rng(7)
CROWD = [(float(u), float(v), float(rng.uniform(0, 6.28))) for u in np.arange(0, 1.1, 0.0095) for v in np.linspace(-0.14, 0.36, 5) + rng.normal(0, 0.02, 5)]
def duo_pos(t):
    """YOU/BRO: walk in the crowd (left side) to the fork, step onto RISK, then walk it."""
    def crowd(tc):
        u = lerp(FORK_U - 0.22, FORK_U - 0.02, min(1, tc / (20 * B)))
        return [road_pt(SAFE, u, 560, -0.30), road_pt(SAFE, u - 0.006, 560, -0.13)]
    def risk(r): return [road_pt(RISK, r, 300, -0.2), road_pt(RISK, max(0, r - 0.008), 300, 0.2)]
    if t < 12 * B: return crowd(t)
    if t < 20 * B:
        k = ease((t - 12 * B) / (8 * B)); c, r = crowd(t), risk(0.10)
        return [c[i] * (1 - k) + r[i] * k for i in range(2)]
    return risk(lerp(0.10, 0.32, ease((t - 40 * B) / (24 * B)) if t > 40 * B else 0.0))

def world(img, cam, t, duo_labels=1.0, duo_walk=True):
    d = ImageDraw.Draw(img)
    for P, w, edge in ((RISK, 300, mix((95, 95, 102), GREEN, 0.45)), (SAFE, 560, (95, 95, 102))):
        poly, L, R = road_poly(cam, P, w)
        d.polygon(poly, fill=(40, 40, 45))
        d.line(L, fill=edge, width=int(2 * SS)); d.line(R, fill=edge, width=int(2 * SS))
    items = []
    spd = 0.012
    for u0, v, ph in CROWD:
        u = (u0 + spd * t) % 1.1 - 0.05
        if u < -0.05 or u > 1.0: continue
        p = road_pt(SAFE, u, 560, v)
        items.append((p[1], "c", p, ph))
    for i, p in enumerate(duo_pos(t)): items.append((p[1], "d", p, i))
    items.sort(key=lambda a: a[0])
    lab = []
    for y, kind, p, ph in items:
        s = depth(p[1]); x, yy = cam.p(p); h = 95 * s * cam.z * SS
        if h < 3 or yy < -50 or yy > H * SS + 200 * SS: continue
        fog = float(np.clip(0.35 + 0.65 * (p[1] - 100) / 1700, 0.3, 1.0))
        if kind == "c":
            fig(d, x, yy, h, "back", ph + t * 9, 1, shade=fog, case=True)
        else:
            fig(d, x, yy, h, "back", t * 9 + ph * 3, 1 if duo_walk else 0, shade=min(1, fog + 0.1), case=t < 16 * B)
            lab.append((x, yy - h - 12 * SS, ["YOU", "BRO"][ph], h))
    sign(d, cam, (575, 1300), 0.9, t)
    for x, y, txt, h in lab: label(d, x, y, txt, float(np.clip(h / (95 * SS) * 0.9, 0.85, 1.4)), duo_labels)

def text(d, y, s, size, col=WHITE, k=1.0):
    if k <= 0: return
    f = F(size); w = d.textlength(s, font=f)
    d.text((W * SS / 2 - w / 2, y * SS + (1 - k) * 30 * SS), s, font=f, fill=mix(col, (16, 16, 18), 1 - k))

# ---------- close-up crowd backdrop ----------
def _backdrop():
    im = background(); d = ImageDraw.Draw(im)
    for row, (yy, h, sh) in enumerate(((1250, 330, 0.30), (1330, 380, 0.38), (1420, 430, 0.46))):
        for x in range(-60, W + 120, int(h * 0.42)):
            xx = x + (row % 2) * h * 0.21
            fig(d, xx * SS, yy * SS, h * SS, "front", 0, 0, shade=sh, tie=True)
    return im.filter(ImageFilter.GaussianBlur(5 * SS))
BACK = None

def closeup(t):
    global BACK
    if BACK is None: BACK = _backdrop()
    tt = t - 20 * B
    zoom = 1 + 0.03 * tt / (20 * B)
    img = BACK.copy(); d = ImageDraw.Draw(img)
    h = 940 * SS * zoom; y = 1700 * SS; xs = (255 * SS, 825 * SS)
    look = ease((tt - 2 * B) / B)            # look at each other
    nod = math.sin(math.pi * np.clip((tt - 4 * B) / (2 * B), 0, 1))
    shake = ease((tt - 6 * B) / (2 * B)) * (1 - ease((tt - 10 * B) / B))
    rip = np.clip((tt - 12 * B) / (2 * B), 0, 1)
    toss = np.clip((tt - 16 * B) / (2 * B), 0, 1)
    turn = tt > 19 * B
    for i, x in enumerate(xs):
        s_in = 1 if i == 0 else -1           # inner hand side for this figure
        def arm(side, x=x, i=i, s_in=s_in):
            sx, sy = x + side * 0.36 * h * 0.47, y - h + 2.05 * 0.13 * h + 0.05 * h
            rest = (x + side * 0.36 * h * 0.58, y - 0.40 * h)
            if side == s_in and shake > 0:
                bob = math.sin(tt * math.pi / B) * 0.02 * h * (shake > 0.9)
                return (lerp(rest[0], 540 * SS + (-12 if i == 0 else 12) * SS, shake), lerp(rest[1], y - 0.50 * h + bob, shake))
            if side == -1 and 0 < rip < 1:            # left hand pulls tie
                k = math.sin(math.pi * rip)
                return (lerp(rest[0], x + 0.02 * h, k), lerp(rest[1], y - 0.80 * h, k))
            if side == 1 and 0 < toss < 1:             # right hand throws case
                k = math.sin(math.pi * toss)
                return (lerp(rest[0], x + 0.30 * h, k), lerp(rest[1], y - 0.95 * h, k))
            return rest
        fig(d, x, y, h, "back" if turn else "front", 0, 0, 1.0, look=(1 if i == 0 else -1) * look if not turn else 0,
            tie=rip < 0.5, case=toss < 0.45, arm=arm, nod=nod, tie_pull=min(1, rip * 2))
        lx = x; label(d, lx, y - h - 30 * SS, ["BRO", "YOU"][i], 1.6)
        if rip >= 0.5:                                 # flying tie
            k = (rip - 0.5) / 0.5 + max(0, tt - 14 * B) / B
            tx, ty = x + (-1 if i == 0 else 1) * 260 * SS * k, y - 0.78 * h - 900 * SS * k + 600 * SS * k * k
            ang = k * 9
            pts = [(0, -60), (14, 40), (0, 70), (-14, 40)]
            pts = [(tx + (px * math.cos(ang) - py * math.sin(ang)) * SS, ty + (px * math.sin(ang) + py * math.cos(ang)) * SS) for px, py in pts]
            d.polygon(pts, fill=TIE)
        if toss >= 0.45:                               # flying briefcase
            k = (toss - 0.45) / 0.55 * 0.6 + max(0, tt - 18 * B) / B * 0.6
            bx = x + 0.3 * h + (-1 if i == 0 else 1) * 120 * SS * k
            by = y - 0.95 * h - 700 * SS * k + 1400 * SS * k * k
            d.rounded_rectangle([bx, by, bx + 0.17 * h, by + 0.13 * h], radius=0.015 * h, fill=(96, 96, 102))
    return img

# ---------- timeline ----------
def frame(t):
    if t < 12 * B:                      # 1: wide shot, hook text
        cam = Cam(545, 1020, lerp(1.0, 1.15, ease(t / (12 * B))))
        img = background(); world(img, cam, t, duo_labels=1.0)
        d = ImageDraw.Draw(img)
        text(d, 250, "EVERYONE TAKES", 76, WHITE, ease(t / 0.15) if t < 6 * B else 1)
        text(d, 345, "THE SAFE ROAD.", 76, WHITE, 1)
        text(d, 455, "ALMOST EVERYONE.", 44, GREEN, ease((t - 7 * B) / B))
    elif t < 20 * B:                    # 2: zoom on the duo leaving the crowd
        k = ease((t - 12 * B) / (8 * B)); dp = duo_pos(t)
        cx, cy = (dp[0][0] + dp[1][0]) / 2, (dp[0][1] + dp[1][1]) / 2 - 60
        cam = Cam(cx + 60, cy, lerp(2.0, 2.4, k))
        img = background(); world(img, cam, t)
    elif t < 40 * B:                    # 3: close-up – look, nod, handshake, rip ties, throw cases
        img = closeup(t)
    else:                               # 4: walk away on RISK road, camera pulls out
        k = ease((t - 40 * B) / (20 * B)); dp = duo_pos(t)
        cx, cy = (dp[0][0] + dp[1][0]) / 2, (dp[0][1] + dp[1][1]) / 2
        cam = Cam(lerp(cx, 545, k), lerp(cy - 80, 1060, k), lerp(2.4, 1.0, k))
        img = background(); world(img, cam, t)
        d = ImageDraw.Draw(img)
        text(d, 250, "THE RISK ROAD", 76, WHITE, ease((t - 46 * B) / B))
        text(d, 345, "IS ALWAYS EMPTY.", 76, WHITE, ease((t - 48 * B) / B))
        text(d, 460, "WHICH ROAD ARE YOU ON?", 50, GREEN, ease((t - 56 * B) / B))
    return img.reduce(SS)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ims = [frame(float(a)) for a in sys.argv[2:]]
        s = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): s.paste(im.resize((360, 640)), (i * 360, 0))
        s.save("chk_road.png")
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
            p.stdin.write(frame(n / FPS).convert("RGB").tobytes())
        p.stdin.close(); sys.exit(p.wait())
