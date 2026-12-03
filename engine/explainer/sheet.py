import sys; from kx import Video; from videos import V
for n in sys.argv[1:]:
    v = Video(V[n]); v.sheet(f"chk_{n}.png"); print(n, round(v.dur,1))
