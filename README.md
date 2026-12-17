# Motion Graphics Explainer 004 — PickUpPro client portal guide

A 1:46 motion-graphics explainer showing clients how to sign in to the PickUpPro portal, book daily pickups and track jobs, on a laptop and phone side by side. Voiceover, ducked music bed and a logo stinger are mixed in code.

Output: 1920×1080, 30 fps, H.264 + AAC, mastered to −14 LUFS (≈ −1.5 dBTP).

## How it works

| Step | File | What it does |
|---|---|---|
| Animation | `explainer.html` | The whole video as one HTML page. `render(t)` draws any moment `t` (seconds) deterministically: email intro, browser tab switch, sign-in, both portal tabs, booking flow, notes and outro. |
| Timing | `timeline/layout.json` | Maps output time → animation time. Scenes stretch to fit each voice line; anchors sync taps to words (e.g. the Overview tab is tapped on "Overview"). |
| Picture | `scripts/render.py` | Steps `render(t)` in headless Chrome and pipes JPEG frames to ffmpeg. |
| Voice timing | `scripts/transcribe.py`, `scripts/segments.py`, `scripts/layout.py` | Word-level transcription (Parakeet TDT via sherpa-onnx), choice of takes (stumbles and retakes dropped), scene layout. Only needed for a new recording. |
| Sound | `scripts/mix.py` | Subtle room reverb on the voice (−20 dB wet, 0.45 s), peak limiting, music extended by 16 beats at a beat-aligned loop, ducking (music ~19 dB under voice, rises in pauses, 60 ms attack / 450 ms release), stinger audio. |
| Master + finish | `build.sh` | Loudness to −14 LUFS with a limiter, 0.6 s dissolve into the stinger, mux. |

## Rebuild

```bash
# Put the media in assets/ (see assets/README.md), then:
./build.sh              # render picture + mix + finish → build/PickUpPro portal guide.mp4
./build.sh --retime     # also re-transcribe and re-time for a new voice recording
```

Requirements: ffmpeg, Google Chrome (or set `CHROME=/path/to/chrome`), Python 3 with
`pip install playwright numpy scipy soundfile librosa pyloudnorm sherpa-onnx`.

`--retime` also needs the speech model in `models/`:
```bash
mkdir -p models && cd models
curl -LO https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2
tar xjf sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2
```

## Editing

- **Words and captions:** edit `CAPS` and the notes cards in `explainer.html`.
- **Look:** CSS at the top of `explainer.html` (palette `#f6f5f2` / `#111` / `#d71f30`).
- **Music level:** `OPEN, DUCK` in `scripts/mix.py` (dB relative to voice loudness).
- **Reverb amount:** `WET` and `rt60` in `scripts/mix.py`.

All logins, emails, company names and prices in the video are `xxxxx` placeholders.
