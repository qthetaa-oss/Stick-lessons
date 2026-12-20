"""13.12.2026 – "3 grandkids got $10,000. Only one kept it." (25 s, loop, payoff at the end)
build: DUR=25 CFG=videos6.py ./build.sh grandkids <seed>"""
import math, sys
from videos4 import *   # noqa

V.clear()
M = 120
ra = 1.07 ** (1 / 12) - 1                                   # ~7 %/yr index fund
inv = [10000 * (1 + ra) ** m for m in range(M + 1)]          # -> $19,672
tr_end = 10000 * 0.9 ** 10                                   # -10 %/yr net -> $3,487
tra = [10000 * 0.9 ** (m / 12) * (1 + (0.16 * math.sin(m * 1.1) + 0.08 * math.sin(m * 2.7)) * (1 - m / M)) for m in range(M + 1)]
tra[-1] = tr_end
gam = [10000 + 4000 * math.sin(math.pi * m / 10) if m <= 5 else max(0.0, 14000 * (1 - (m - 5) / 8)) for m in range(M + 1)]
gam = [g if m < 13 else 0.0 for m, g in enumerate(gam)]

hide = lambda col: (lambda m, v, c: ("$???", GREY) if m < M - 0.5 else (M_(v), col))
gnum = lambda m, v, c: (M_(v), RED if v < 10000 else WHITE)

V["grandkids"] = dict(M=M, years=10, dur=25.0, final_t=20.6, disc_t=21.6, scale_min=20000, fade_in=False, fade_out=False,
    counter=lambda m, t: f"YEAR {max(1, min(10, int(m // 12) + 1))}",
    events=[], keys=[(2.0, 0), (5.0, 6), (9.5, 24), (15.5, 60), (20.5, 120)],
    rows=[row("THE GAMBLER", gam, "red", lambda m, v: ("ALL IN ON ONE BET", RED) if m >= 6 else ("FEELING LUCKY", GREY), num=gnum, final="sad"),
          row("THE TRADER", tra, "white", lambda m, v: ("FEES. PANIC SELLS.", RED) if m >= 24 else ("BUYS. SELLS. REPEAT.", GREY), num=hide(WHITE)),
          row("THE INVESTOR", inv, "green", "INDEX FUND · HANDS OFF", accent=True, num=hide(GREEN), final="cheer")],
    captions=[CAP(0, 5.0, 170, "GRANDMA LEFT 3 GRANDKIDS", 46), CAP(0, 5.0, 232, "$10,000 EACH.", 64, GREEN),
              CAP(2.0, 6.2, 315, "10 YEARS LATER, ONLY ONE STILL HAS IT.", 36, GREY),
              CAP(6.4, 9.4, 180, "YEAR 2: THE GAMBLER IS BROKE.", 42, RED),
              CAP(9.6, 15.4, 180, "THE TRADER IS \"ALMOST BACK\".", 42),
              CAP(15.6, 20.5, 180, "THE INVESTOR DID… NOTHING.", 46, GREEN),
              CAP(20.8, 99, 160, f"$0 · {M_(tr_end)} · {M_(inv[-1])}", 46),
              CAP(22.4, 99, 235, "WHICH GRANDKID ARE YOU?", 50, GREEN, "k")],
    disclaimer=["ILLUSTRATION: ~7%/YR INDEX, TRADER -10%/YR NET.", "NOT FINANCIAL ADVICE."])

if __name__ == "__main__":
    name, mode = sys.argv[1], sys.argv[2]
    v = Video(V[name])
    if mode == "still":
        from PIL import Image
        ims = [v.render(float(t)) for t in sys.argv[3:]]
        s = Image.new("RGB", (1080 * len(ims), 1920))
        for i, im in enumerate(ims): s.paste(im, (i * 1080, 0))
        s.resize((360 * len(ims), 640)).save(f"chk_{name}.png")
    elif mode == "audio": v.audio(f"{name}.wav")
    elif mode == "nums":
        for r in V[name]["rows"]: print(r["name"], round(r["value"][-1]))
    else: sys.exit(v.encode(float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]))
