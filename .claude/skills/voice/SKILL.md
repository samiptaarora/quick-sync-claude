---
name: voice
description: Generate voiceover (VO) audio for free — Hindi, Hinglish, Indian English, or any language — and sync it to videos. Use whenever the user asks for a voiceover, narration, TTS, "awaaz", "VO", a voice for a promo/explainer/reel, subtitles from a script, or wants a bang-motion video to have sound. Covers free engines only: edge-tts (cloud, best quality, no key), Piper (offline, CPU), AI4Bharat Indic-TTS, Parler-TTS / Indic Parler-TTS, and pratidhvani (consented voice cloning).
---

# Voice — free voiceover for videos

All engines here are free. Pick by need, not habit:

| Engine | Repo | Runs | Licence | Use when |
|---|---|---|---|---|
| **edge-tts** (default) | https://github.com/rany2/edge-tts | Microsoft's free Edge read-aloud service; needs internet to `speech.platform.bing.com`; no key, no GPU | code LGPL-3.0; the service has no published licence | best natural Hindi/Hinglish quality, fastest; drafts and most videos |
| **Piper** | https://github.com/OHF-Voice/piper1-gpl | fully offline, CPU, fast | GPL-3.0 (each voice has its own licence: check the model card) | no internet, privacy, or the edge service is blocked |
| **Indic-TTS** | https://github.com/AI4Bharat/Indic-TTS | offline, Python + Coqui models, GPU recommended | MIT | pure Hindi or 13+ Indian languages with Indian-trained models |
| **Parler-TTS** | https://github.com/huggingface/parler-tts | offline, PyTorch, GPU recommended | Apache-2.0 | voice described in words ("calm female, fast pace"); for Indian languages use AI4Bharat's `indic-parler-tts` checkpoint |
| **pratidhvani** | https://github.com/svayatta/pratidhvani | self-hosted voice cloning for Indian accents | Apache-2.0 code, no audio licensed | cloning a voice the speaker has CONSENTED to; output is watermarked |

Paid engines (ElevenLabs, Fish Audio paid tiers, etc.) are out of scope for this skill.
Never clone a real person's voice without their consent, and never use a cloned voice to impersonate someone.

## Quick start

```bash
pip install edge-tts piper-tts          # once
python3 .claude/skills/voice/scripts/vo.py --text "Quick Sync: 5 minute, poori team" --out vo.mp3
python3 .claude/skills/voice/scripts/vo.py --file script.txt --voice hi-IN-MadhurNeural --rate=+8% --out vo.mp3
python3 .claude/skills/voice/scripts/vo.py --engine piper --file script.txt --out vo.wav   # offline
```

`vo.py` writes the audio, plus a `.srt` next to it (edge-tts gives timed subtitles; Piper gives one cue per line, timed by
measuring each line's audio).

## Voices that work for Hinglish

edge-tts (list all with `edge-tts --list-voices | grep -E "hi-IN|en-IN"`):
- `hi-IN-SwaraNeural`: female, warm; the default here. Reads Roman-script Hinglish well.
- `hi-IN-MadhurNeural`: male, clear; good for promos.
- `en-IN-NeerjaNeural` / `en-IN-PrabhatNeural`: Indian English; use when the script is mostly English with a few Hindi words.

Piper: `hi_IN-rohan-medium` (male). `vo.py` downloads it on first use with `python3 -m piper_tts.download_voices`.
Other Hindi voices are listed at https://huggingface.co/rhasspy/piper-voices.

## Writing the script so it sounds right

- One sentence per line. Short lines = natural pauses and cleaner subtitle cues.
- Hinglish in Roman script reads best with `hi-IN-*` voices. If a Hindi word is mispronounced, write it in Devanagari
  (`मीटिंग`), or respell it phonetically (`Claude` → `Klod`).
- Numbers: write how they should be said (`5 minute` → `paanch minute` if the voice reads "five").
- Speed: promos `--rate=+5%` to `+12%`; explainers `--rate=-5%` to `0%`.
- Brand names: test once alone (`--text "Quick Sync"`) before the full script.

## Syncing VO to a bang-motion video

1. Write `vo-script.md` alongside the video's `index.html`, one line per beat.
2. Generate: `vo.py --file vo-script.txt --out assets/vo.mp3` (also writes `assets/vo.srt`).
3. Read sentence boundaries from the `.srt` (or `ffmpeg -af silencedetect=n=-35dB:d=0.25`), then retime the GSAP
   timeline so each beat starts on its line (bang-motion `references/explainer.md`, "Penyerahan" / VO sync).
4. Add the audio to the page through bang-motion's sound path (play with timeline, hold frame 0 if autoplay is blocked).
5. For the MP4: render frames as usual, then mux:
   `ffmpeg -i video.mp4 -i vo.mp3 -c:v copy -c:a aac -b:a 192k -shortest out.mp4`
   Add music under VO at about -18 dB: `-filter_complex "[2:a]volume=0.12[m];[1:a][m]amix=inputs=2:duration=first"`.

## When an engine cannot be reached

- edge-tts fails with a connection or 403 error: the network blocks `speech.platform.bing.com`. Switch to `--engine piper`,
  or give the user the exact `vo.py` command to run on their own machine and ask them to send back the audio.
- Piper's voice download fails: the network blocks `huggingface.co`. The user can download the `.onnx` and `.onnx.json`
  from the voices page and pass `--model path/to/voice.onnx`.
- Indic-TTS / Parler / pratidhvani need large model downloads and, in practice, a GPU: suggest them only when the user
  asks for offline Indian-language quality or consented voice cloning, and follow each repo's README for setup.
