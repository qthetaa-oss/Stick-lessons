import sys, json; from kx import Video; from videos import V
n, k, K, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
T = json.load(open("timings.json"))[n]
tm = [(T[i], T[i + 1]) for i in range(len(T) - 1)]
v = Video(V[n], timings=tm, tail=1.4); seg = v.dur / K
if k < 0: print(round(v.dur, 2)); sys.exit()
sys.exit(v.encode(round(k*seg*30)/30, round((k+1)*seg*30)/30 if k < K-1 else v.dur, out))
