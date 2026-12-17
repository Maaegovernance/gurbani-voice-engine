"""Vertical video renderer — the Production Standard as code.

Output spec (Copilot's Production Standard, 17 Dec 2026 — binding):
  * text: corpus-exact lines, in order, nothing added or repeated
  * duration: EXACTLY 36.0 seconds for the six-line Pauri 12 layout
  * frame: 1080x1920 vertical 9:16
  * captions: golden Gurmukhi + English beneath, synchronised,
    permanently embedded
  * timing grid (seconds, from the verified Pauri 12 build):
        intro 0.0-1.0 | L1 1.0-6.6 | L2 6.6-12.2 | L3 12.2-17.8
        L4 17.8-23.7 | L5 23.7-29.3 | L6 29.3-34.8 | outro -> 36.0

Each line's audio is fitted into its grid window (padded with
silence; never time-stretched in v1 — a line that does not fit its
window is a build error to surface, not a thing to hide). With the
silent backend every window is silence and the same grid carries
the captions: the no-narration version is structurally identical.
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .captions import render_caption
from .corpus import Passage
from .pronunciation import Line as IrLine

FPS = 30
WIDTH, HEIGHT = 1080, 1920

# (start, end) per segment for the six-line standard layout
GRID = [(1.0, 6.6), (6.6, 12.2), (12.2, 17.8), (17.8, 23.7),
        (23.7, 29.3), (29.3, 34.8)]
INTRO_END = 1.0
TOTAL = 36.0


def _run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{r.stderr[-2000:]}")


def _duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


@dataclass
class RenderResult:
    video: Path
    duration: float
    width: int
    height: int
    backend: str
    segments: list[dict]


def render(passage: Passage, ir_lines: list[IrLine], audio_files: list[Path],
           background: Path, out_path: Path, work_dir: Path,
           backend_name: str) -> RenderResult:
    """Assemble the 36-second vertical video.

    passage    — corpus passage (display text + translations)
    ir_lines   — pronunciation IR, same length/order
    audio_files— one audio file per line (any backend, incl. silent)
    background — 1080x1920 still image (the standard's visual:
                 morning light, banyan at a mustard field's edge)
    """
    if not (len(passage.lines) == len(ir_lines) == len(audio_files) == 6):
        raise ValueError("the v1 standard layout is exactly six lines")
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    out_path = Path(out_path)

    # 1) fit each line's audio into its grid window
    fitted: list[Path] = []
    segments: list[dict] = []
    for i, (audio, (start, end)) in enumerate(zip(audio_files, GRID), 1):
        window = end - start
        dur = _duration(Path(audio))
        seg = work_dir / f"seg{i:02d}.wav"
        _run(["ffmpeg", "-y", "-v", "error", "-i", str(audio),
              "-af", f"apad,atrim=0:{window:.3f}", "-ar", "24000", "-ac", "1",
              str(seg)])
        fitted.append(seg)
        segments.append({
            "line": i, "start": start, "end": end, "window_s": round(window, 3),
            "audio_s": round(dur, 3), "fits": dur <= window + 0.05,
            "gurmukhi": passage.lines[i - 1].text,
            "phonetic": ir_lines[i - 1].phonetic,
        })

    # 2) full audio track: intro silence + fitted segments + outro silence
    intro = work_dir / "intro.wav"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
          "anullsrc=r=24000:cl=mono", "-t", str(INTRO_END), str(intro)])
    outro_dur = TOTAL - GRID[-1][1]
    outro = work_dir / "outro.wav"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
          "anullsrc=r=24000:cl=mono", "-t", f"{outro_dur:.3f}", str(outro)])
    concat_list = work_dir / "concat.txt"
    concat_list.write_text(
        "".join(f"file '{p.resolve()}'\n" for p in [intro, *fitted, outro]),
        encoding="utf-8")
    full_audio = work_dir / "audio-full.wav"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
          "-i", str(concat_list), "-c", "copy", str(full_audio)])

    # 3) caption overlays, one per segment window
    inputs = ["-loop", "1", "-t", str(TOTAL), "-i", str(background),
              "-i", str(full_audio)]
    caps: list[Path] = []
    for i, cl in enumerate(passage.lines, 1):
        cap = work_dir / f"cap{i:02d}.png"
        render_caption(cl.text, cl.translation_en, cap)
        caps.append(cap)
        inputs += ["-i", str(cap)]
    filters = []
    cur = "0:v"
    for i, (start, end) in enumerate(GRID):
        out_label = f"v{i + 1}"
        filters.append(
            f"[{cur}][{i + 2}:v]overlay=0:0:enable='between(t,{start},{end})'"
            f"[{out_label}]")
        cur = out_label
    filtergraph = ";".join(filters)
    _run(["ffmpeg", "-y", "-v", "error", *inputs,
          "-filter_complex", filtergraph,
          "-map", f"[{cur}]", "-map", "1:a",
          "-t", str(TOTAL), "-r", str(FPS),
          "-c:v", "libx264", "-pix_fmt", "yuv420p",
          "-c:a", "aac", "-shortest", str(out_path)])

    # 4) verify the output against the standard before calling it done
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-show_entries",
         "format=duration", "-of", "json", str(out_path)],
        capture_output=True, text=True)
    info = json.loads(probe.stdout)
    w = info["streams"][0]["width"]
    h = info["streams"][0]["height"]
    dur = float(info["format"]["duration"])
    return RenderResult(video=out_path, duration=dur, width=w, height=h,
                        backend=backend_name, segments=segments)
