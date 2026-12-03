import json, re, subprocess, sys
def silences(path, db=-35, d=0.25):
    out = subprocess.run(["ffmpeg","-i",path,"-af",f"silencedetect=noise={db}dB:d={d}","-f","null","-"],capture_output=True,text=True).stderr
    s = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]; e = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path],capture_output=True,text=True).stdout)
    return list(zip(s, e)), dur
def align(path, paras):
    """paras: list of text chunks, one per scene. returns scene start times snapped to pauses."""
    sil, dur = silences(path)
    # speech segments
    segs = []; t = 0.0
    for a, b in sil:
        if a > t: segs.append((t, a))
        t = b
    if t < dur: segs.append((t, dur))
    # trim leading silence
    total = sum(b - a for a, b in segs)
    L = [len(re.sub(r"\s+", "", p)) for p in paras]; C = sum(L)
    def time_at(frac):
        x = frac * total
        for a, b in segs:
            if x <= b - a: return a + x
            x -= b - a
        return dur
    mids = [(a + b) / 2 for a, b in sil]
    starts = [0.0]; acc = 0
    for k in range(1, len(paras)):
        acc += L[k - 1]; est = time_at(acc / C)
        cand = min((m for m in mids if m > starts[-1] + 0.8), key=lambda m: abs(m - est), default=est)
        starts.append(cand)
    end_speech = segs[-1][1]
    return starts, end_speech, dur
if __name__ == "__main__":
    pass
