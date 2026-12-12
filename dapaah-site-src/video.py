#!/usr/bin/env python3
"""Turn a raw video into web-ready files for the site.

    python3 video.py <input-file> <name> [snippet_start_seconds]

Writes to static/assets/video/:
  <name>.jpg          poster / thumbnail (frame from the snippet start)
  <name>-snippet.mp4  8 s silent loop, 720p, autoplays on profiles
  <name>.mp4          full video with sound, max 1080p, kept under ~24 MB when possible
Then add {"src": "video/<name>", "title": "..."} to that person's "videos" list in build.py.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "static", "assets", "video")


def run(*a):
    subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    return float(json.loads(r.stdout)["format"]["duration"])


def main():
    src, name = sys.argv[1], sys.argv[2]
    dur = duration(src)
    start = float(sys.argv[3]) if len(sys.argv) > 3 else min(max(dur * 0.2, 0), max(dur - 8, 0))
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, name)
    scale720 = "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'"
    scale1080 = "scale='if(gt(iw,ih),-2,min(1080,iw))':'if(gt(iw,ih),min(1080,ih),-2)'"
    run("ffmpeg", "-y", "-ss", str(start), "-i", src, "-frames:v", "1", "-vf", scale1080, "-q:v", "3", base + ".jpg")
    run("ffmpeg", "-y", "-ss", str(start), "-t", "8", "-i", src, "-an", "-vf", scale720 + ",fps=30",
        "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-crf", "28", "-preset", "slow",
        "-movflags", "+faststart", base + "-snippet.mp4")
    # full video: aim for ~22 MB (Cloudflare Workers assets cap files at 25 MiB)
    kbps = max(500, int(22 * 8192 / max(dur, 1)) - 128)
    run("ffmpeg", "-y", "-i", src, "-vf", scale1080, "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-b:v", f"{min(kbps, 4500)}k", "-maxrate", f"{min(kbps, 4500) * 2}k", "-bufsize", f"{min(kbps, 4500) * 2}k",
        "-preset", "slow", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", base + ".mp4")
    for f in (".jpg", "-snippet.mp4", ".mp4"):
        print(f"{name}{f}: {os.path.getsize(base + f) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
