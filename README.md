# Roblox Mega Studio

Free-first, modular Roblox ability and cinematic production toolkit. Original Luau implementation; no third-party code vendored.

## Architecture
![Architecture](docs/architecture.svg)

## Setup
Install Rojo, run `rojo serve`, connect the Roblox Studio plugin, then play-test. See `docs/research.md` for upstream references and limitations.

## Borrowed Light

A rooftop courier gives her sibling the city's last light and leaps across a gap. The second edit adds eye tracking, expressive hand gestures, a projected shadow pass and a skyline that relights in a traveling wave. The default cut has captions and stereo effects. [Local Kokoro production](docs/VOICE.md) supports separate dialogue and narration stems and waveform-driven mouth opening. The Apple Silicon synthesis path still needs a native hardware test.

Start with the [production guide](docs/WORKFLOW.md), [independent review](docs/REVIEW_V2.md), [baseline](docs/BASELINE.md) and [tool comparison](docs/CANDIDATES.md). The offline Python renderer runs separately from the Luau game. Native Studio testing remains pending.

```sh
./install.sh
.venv/bin/python studio.py render --size 1080x1920 --out build/vertical
.venv/bin/python tools/proofs.py build/vertical
```
