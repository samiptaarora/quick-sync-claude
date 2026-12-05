#!/usr/bin/env python3
"""Free voiceover: script text -> audio (+ .srt). Engines: edge (default, edge-tts) or piper (offline).

  python3 vo.py --text "Namaste" --out vo.mp3
  python3 vo.py --file script.txt --voice hi-IN-MadhurNeural --rate=+8% --out vo.mp3
  python3 vo.py --engine piper --file script.txt --out vo.wav [--voice hi_IN-rohan-medium | --model x.onnx]
"""
import argparse, os, shutil, subprocess, sys, tempfile, wave


def run(cmd, **kw):
    r = subprocess.run(cmd, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}")
    return r


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def to_target(wav, out):
    if out.lower().endswith(".wav"):
        shutil.move(wav, out)
    else:
        if not shutil.which("ffmpeg"):
            sys.exit("ffmpeg needed to write non-wav output; use --out something.wav")
        run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, out])


def edge(text, a):
    if not shutil.which("edge-tts"):
        sys.exit("edge-tts not installed: pip install edge-tts")
    voice = a.voice or "hi-IN-SwaraNeural"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(text)
    cmd = ["edge-tts", "-f", f.name, "-v", voice, f"--rate={a.rate}", f"--pitch={a.pitch}",
           "--write-media", a.out, "--write-subtitles", os.path.splitext(a.out)[0] + ".srt"]
    if subprocess.run(cmd).returncode:
        sys.exit("edge-tts failed (network may block speech.platform.bing.com). Try --engine piper.")
    os.unlink(f.name)


def piper(text, a):
    model = a.model
    data = os.path.expanduser(a.data_dir)
    if not model:
        name = a.voice or "hi_IN-rohan-medium"
        model = os.path.join(data, name + ".onnx")
        if not os.path.exists(model):
            os.makedirs(data, exist_ok=True)
            run([sys.executable, "-m", "piper_tts.download_voices", name, "--download-dir", data])
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    tmp = tempfile.mkdtemp()
    parts, cues, t = [], [], 0.0
    gap = a.gap
    for i, line in enumerate(lines):
        p = os.path.join(tmp, f"{i:03}.wav")
        run([sys.executable, "-m", "piper_tts", "-m", model, "-f", p,
             "--length-scale", str(a.length_scale)], input=line.encode())
        with wave.open(p) as w:
            dur = w.getnframes() / w.getframerate()
            params = w.getparams()
        cues.append((t, t + dur, line))
        parts.append(p)
        t += dur + gap
    merged = os.path.join(tmp, "all.wav")
    with wave.open(merged, "wb") as o:
        o.setparams(params)
        silence = b"\0" * int(params.framerate * gap) * params.sampwidth * params.nchannels
        for i, p in enumerate(parts):
            with wave.open(p) as w:
                o.writeframes(w.readframes(w.getnframes()))
            if i < len(parts) - 1:
                o.writeframes(silence)
    to_target(merged, a.out)
    with open(os.path.splitext(a.out)[0] + ".srt", "w", encoding="utf-8") as f:
        for n, (s, e, line) in enumerate(cues, 1):
            f.write(f"{n}\n{srt_time(s)} --> {srt_time(e)}\n{line}\n\n")
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--text")
    src.add_argument("--file")
    ap.add_argument("--out", default="vo.mp3")
    ap.add_argument("--engine", choices=["edge", "piper"], default="edge")
    ap.add_argument("--voice", help="edge: hi-IN-SwaraNeural | hi-IN-MadhurNeural | en-IN-NeerjaNeural ...; piper: hi_IN-rohan-medium")
    ap.add_argument("--rate", default="+0%", help="edge only, e.g. +8%% or -5%%")
    ap.add_argument("--pitch", default="+0Hz", help="edge only, e.g. -2Hz")
    ap.add_argument("--model", help="piper: path to a .onnx voice (skips download)")
    ap.add_argument("--data-dir", default="~/.cache/piper-voices")
    ap.add_argument("--length-scale", type=float, default=1.0, help="piper: <1 faster, >1 slower")
    ap.add_argument("--gap", type=float, default=0.3, help="piper: silence between lines (s)")
    a = ap.parse_args()
    text = a.text if a.text is not None else open(a.file, encoding="utf-8").read()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    (edge if a.engine == "edge" else piper)(text, a)
    print("wrote", a.out, "+", os.path.splitext(a.out)[0] + ".srt")


if __name__ == "__main__":
    main()
