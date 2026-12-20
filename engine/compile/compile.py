"""Stick Lessons – weekly 16:9 compilation from finished vertical shorts.
usage: python3 compile.py <list.json> <out_name>
list.json: {"title": "...", "hook": ["LINE 1", "LINE 2"], "clips": [["videos/v2/06_car.mp4", "Your car is keeping you poor"], ...]}
Writes out/<out_name>.mp4, out/<out_name>_chapters.txt, out/<out_name>_thumb.jpg
"""
import json, os, subprocess, sys, textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/inter/"
GREEN, WHITE, GREY = (57, 229, 140), (245, 245, 245), (150, 150, 158)
def F(s, w="Bold"): return ImageFont.truetype(FD + f"Inter-{w}.otf", s)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def sidebar(i, n, title, path):
    im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # left panel
    d.text((80, 330), f"LESSON {i}", font=F(46), fill=GREEN)
    y = 400
    for line in textwrap.wrap(title.upper(), 12):
        d.text((80, y), line, font=F(60), fill=WHITE); y += 72
    d.text((80, 980), f"{i} / {n}", font=F(30), fill=GREY)
    # right panel
    d.text((1460, 980), "STICK LESSONS", font=F(30), fill=GREY)
    im.save(path)

def card(lines, path, sub="STICK LESSONS"):
    im = Image.new("RGB", (1920, 1080), (12, 12, 14)); d = ImageDraw.Draw(im)
    f = F(96); y = 540 - len(lines) * 60
    for k, ln in enumerate(lines):
        w = d.textlength(ln, font=f); d.text(((1920 - w) / 2, y), ln, font=f, fill=GREEN if k == len(lines) - 1 else WHITE); y += 120
    w = d.textlength(sub, font=F(34)); d.text(((1920 - w) / 2, 900), sub, font=F(34), fill=GREY)
    im.save(path)

def render_clip(args):
    src, side, out = args
    fc = ("[0:v]scale=1920:-2,crop=1920:1080,boxblur=40:3,eq=brightness=-0.32:saturation=0.6[bg];"
          "[0:v]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[v];[v][1:v]overlay=0:0,format=yuv420p[o]")
    tmp = out.replace(".mp4", ".part.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", side, "-filter_complex", fc,
                    "-map", "[o]", "-map", "0:a", *ENC, tmp], check=True)
    os.replace(tmp, out)

def main(cfg_path, name):
    cfg = json.load(open(cfg_path)); tmp = os.path.join(HERE, "tmp", name); os.makedirs(tmp, exist_ok=True)
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    clips = cfg["clips"]; n = len(clips)
    # intro card (3 s, silent)
    card(cfg["hook"], f"{tmp}/intro.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{tmp}/intro.png", "-f", "lavfi", "-i",
                    "anullsrc=r=48000:cl=stereo", "-vf", "format=yuv420p,loop=-1:1,trim=duration=3", "-t", "3", *ENC, f"{tmp}/00.mp4"], check=True)
    jobs = []
    for i, (src, title) in enumerate(clips, 1):
        sidebar(i, n, title, f"{tmp}/side{i:02d}.png")
        jobs.append((os.path.join(ROOT, src), f"{tmp}/side{i:02d}.png", f"{tmp}/{i:02d}.mp4"))
    with ThreadPoolExecutor(4) as ex: list(ex.map(render_clip, jobs))
    files = [f"{tmp}/00.mp4"] + [j[2] for j in jobs]
    with open(f"{tmp}/list.txt", "w") as fh:
        for f in files: fh.write(f"file '{f}'\n")
    out = os.path.join(HERE, "out", f"{name}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out], check=True)
    # chapters
    t, lines = 0.0, []
    for f, (src, title) in zip(files, [("", "Intro")] + clips):
        lines.append(f"{int(t // 60):02d}:{int(t % 60):02d} {title}")
        t += float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
    open(os.path.join(HERE, "out", f"{name}_chapters.txt"), "w").write("\n".join(lines) + "\n")
    make_thumb(cfg, tmp, name)
    print(out, t)

def make_thumb(cfg, tmp, name):
    clips = cfg["clips"]; th = Image.new("RGB", (1280, 720), (12, 12, 14))
    for k, (src, _) in enumerate(clips[:3]):
        p = os.path.join(ROOT, src); fr = f"{tmp}/th{k}.png"
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(max(0, dur - 4)), "-i", p, "-frames:v", "1", fr], check=True)
        th.paste(Image.open(fr).convert("RGB").resize((200, 356)), (650 + k * 205, 182))
    d = ImageDraw.Draw(th); L = cfg.get("thumb", cfg["hook"])
    for k, ln in enumerate(L):
        d.text((50, 360 - len(L) * 55 + k * 110), ln, font=F(92), fill=GREEN if k == len(L) - 1 else WHITE)
    th.save(os.path.join(HERE, "out", f"{name}_thumb.jpg"), quality=92)

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "post":
        cfg = json.load(open(sys.argv[1])); tmp = os.path.join(HERE, "tmp", sys.argv[2]); make_thumb(cfg, tmp, sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
