#!/usr/bin/env python3
"""Re-encode published MP4s to browser-compatible H.264 without changing geometry.

Usage:
  python scripts/repair_browser_videos.py --ffmpeg /path/to/ffmpeg

Each output is written beside its source, probed, and atomically replaces the
source only after encoding succeeds. Frames, dimensions, and frame rate are
checked. The historical Git commit retains the original MPEG-4 Part 2 files.
"""
from __future__ import annotations
import argparse, csv, json, os, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOVIES = ROOT / "assets" / "movies"
PROBE = os.environ.get("FFPROBE", "ffprobe")

def probe(path: Path) -> dict:
    raw = subprocess.check_output([
        PROBE, "-v", "error", "-count_frames", "-show_streams", "-show_format",
        "-of", "json", str(path)
    ], text=True)
    d = json.loads(raw)
    videos = [s for s in d["streams"] if s.get("codec_type") == "video"]
    if len(videos) != 1:
        raise RuntimeError(f"Expected one video stream in {path}, found {len(videos)}")
    return {"stream": videos[0], "format": d["format"],
            "audio": any(s.get("codec_type") == "audio" for s in d["streams"])}

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffmpeg", required=True)
    ap.add_argument("--crf", type=int, default=17)
    args = ap.parse_args()
    rows=[]
    for src in sorted(MOVIES.glob("*.mp4")):
        before = probe(src)
        fd, tmpname = tempfile.mkstemp(prefix=src.stem+".web-", suffix=".mp4", dir=MOVIES)
        os.close(fd); tmp=Path(tmpname); tmp.unlink()
        cmd=[args.ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src),
             "-map", "0:v:0", "-map_metadata", "0", "-c:v", "libx264", "-preset", "medium",
             "-crf", str(args.crf), "-profile:v", "high", "-level:v", "5.1",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        if before["audio"]:
            cmd += ["-map", "0:a?", "-c:a", "aac", "-b:a", "128k"]
        else:
            cmd += ["-an"]
        cmd += [str(tmp)]
        print(f"Encoding {src.name} ({src.stat().st_size} bytes)", flush=True)
        try:
            subprocess.run(cmd, check=True)
            after=probe(tmp)
            a,b=before["stream"],after["stream"]
            for k in ("width","height","r_frame_rate","nb_read_frames"):
                if str(a.get(k)) != str(b.get(k)):
                    raise RuntimeError(f"{src.name}: {k} changed {a.get(k)} -> {b.get(k)}")
            if b.get("codec_name") != "h264" or b.get("pix_fmt") != "yuv420p":
                raise RuntimeError(f"{src.name}: unexpected output codec/pixel format")
            subprocess.run([args.ffmpeg, "-v", "error", "-i", str(tmp), "-f", "null", "-"], check=True)
            size=tmp.stat().st_size
            os.replace(tmp,src)
            rows.append([src.name,a.get("codec_name"),b.get("codec_name"),b.get("profile"),
                         b.get("pix_fmt"),b.get("width"),b.get("height"),b.get("r_frame_rate"),
                         b.get("nb_read_frames"),before["format"].get("duration"),size])
            print(f"  OK H.264 {b.get('profile')} {b.get('pix_fmt')} {b.get('width')}x{b.get('height')} "
                  f"{b.get('nb_read_frames')} frames, {size} bytes", flush=True)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
    out=ROOT/"assets"/"data"/"BROWSER_VIDEO_AUDIT.csv"
    with out.open("w",newline="") as f:
        w=csv.writer(f); w.writerow(["file","source_codec","published_codec","profile","pixel_format",
                                     "width","height","frame_rate","frames","duration_s","bytes"]); w.writerows(rows)
    print(f"Verified and updated {len(rows)} movies; audit: {out.relative_to(ROOT)}")

if __name__ == "__main__": main()
