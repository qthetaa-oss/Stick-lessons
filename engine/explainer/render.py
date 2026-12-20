import sys; from kx import Video; from videos import V
n, k, K, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
v = Video(V[n]); seg = v.dur / K
sys.exit(v.encode(round(k*seg*30)/30, round((k+1)*seg*30)/30 if k < K-1 else v.dur, out))
