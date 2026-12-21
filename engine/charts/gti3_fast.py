import sys, math, subprocess, wave
import numpy as np, cv2
import gti3 as G
from PIL import Image, ImageDraw
LOW = [c for c in G.CAPTIONS if c[2] >= 1200]
TOP = [c for c in G.CAPTIONS if c[2] < 1200]
W, H, FPS = 1080, 1920, 30
C = G.COLS
# (t0, t1, target x, target y, zoom start, zoom end)  target None = wide
CUTS = [
 (0.0, 0.7, None), (0.7, 1.3, C[0], 860, 1.95, 2.15), (1.3, 1.9, C[1], 860, 1.95, 2.15), (1.9, 2.5, C[2], 860, 1.95, 2.15),
 (2.5, 3.1, None), (3.1, 4.0, C[0], 860, 1.95, 2.15), (4.0, 5.5, C[1], 860, 1.95, 2.15), (5.5, 6.4, C[0], 860, 1.95, 2.15),
 (6.4, 7.4, None), (7.4, 8.6, C[2], 860, 1.95, 2.15), (8.6, 9.6, None), (9.6, 10.8, C[1], 860, 1.95, 2.15),
 (10.8, 11.8, None), (11.8, 13.0, C[2], 860, 1.95, 2.15), (13.0, 14.0, C[0], 860, 1.95, 2.15), (14.0, 15.3, None),
 (15.3, 16.6, C[1], 860, 1.95, 2.15), (16.6, 19.4, C[2], 860, 1.95, 2.15), (19.4, 20.6, C[2], 860, 2.6, 2.25),
 (20.6, 99, None),
]
BAND = 385  # header (hook + age) always stays readable
def draw_low(arr, t):
    im = Image.fromarray(arr); dr = ImageDraw.Draw(im)
    act = [c for c in LOW if c[0] <= t < c[1]][-1:]   # only the newest caption in close-ups
    for t0, t1, y, text, size, col, wt in act:
        if True:
            a = min(1, (t - t0) / 0.15, (t1 - t) / 0.2)
            yy = 1405
            f = G.fnt(wt, int(size * 1.15))
            tw = G.tracked(ImageDraw.Draw(Image.new("L", (1, 1))), (0, 0), text, f, 0, track=0.1)
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).rounded_rectangle([540 - tw / 2 - 26, yy - size * 0.9, 540 + tw / 2 + 26, yy + size * 1.0], 14, fill=(8, 8, 10, int(250 * a)))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB"); dr = ImageDraw.Draw(im)
            G.tracked(dr, (540, yy), text, f, G.with_alpha(col, a) + (255,), track=0.1, anchor="c")
    return np.asarray(im)
VIG = None
def frame(t):
    global VIG
    for c in CUTS:
        if c[0] <= t < c[1]: break
    if c[2] is None: return np.asarray(G.render(t))
    G.CAPTIONS[:] = TOP
    try: img = np.asarray(G.render(t))
    finally: G.CAPTIONS[:] = TOP + LOW
    _, t0, t1, cx, cy, z0, z1 = (None,) + c
    k = (t - t0) / max(0.01, min(t1, G.DUR) - t0); z = z0 + (z1 - z0) * k
    cw, chh = W / z, (H - BAND) / z
    x0 = cx - cw / 2; y0 = min(max(cy - chh / 2, BAND), H - chh)
    M = np.float32([[z, 0, -x0 * z], [0, z, BAND - y0 * z]])
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(12, 12, 12))
    if VIG is None:
        x = np.abs(np.arange(W) - W / 2) / (W / 2)
        VIG = (255 * np.clip(1 - np.clip((x - 0.55) / 0.45, 0, 1) * 0.85, 0, 1)).astype(np.uint8)
        VIG = np.repeat(np.tile(VIG, (H, 1))[:, :, None], 3, 2)
    out = cv2.multiply(out, VIG, scale=1 / 255)
    out[:BAND] = img[:BAND]
    out = draw_low(out, t)
    if t - t0 < 0.07: out = cv2.addWeighted(out, 0.75, np.full_like(out, 255), 0.25, 0)  # tiny flash on cut
    return out
def cut_audio(path):
    SR = 44100; n = int(SR * G.DUR); out = np.zeros(n)
    for c in CUTS[1:]:
        i = int(c[0] * SR); L = int(0.12 * SR); x = np.arange(L) / SR
        s = np.random.default_rng(int(c[0] * 10)).normal(0, 1, L) * np.exp(-x * 40) * 0.25
        out[i:i + L] += s[:max(0, min(L, n - i))]
    st = (np.stack([out, out], 1) * 32767).clip(-32767, 32767).astype(np.int16)
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
if __name__ == "__main__":
    if sys.argv[1] == "still":
        ims = [cv2.resize(frame(float(x)), (360, 640)) for x in sys.argv[2:]]
        cv2.imwrite("chkf.png", cv2.cvtColor(np.hstack(ims), cv2.COLOR_RGB2BGR))
    elif sys.argv[1] == "audio": cut_audio("cuts.wav")
    else:
        t0, t1, out = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
        p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(round(t0 * FPS), round(t1 * FPS)): p.stdin.write(np.ascontiguousarray(frame(n / FPS)).tobytes())
        p.stdin.close(); sys.exit(p.wait())
