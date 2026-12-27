# Roblox Mega Studio

Free-first, modular Roblox ability and cinematic production toolkit. Original Luau implementation; no third-party code vendored.

## Architecture
![Architecture](docs/architecture.svg)

## Setup
Install Rojo, run `rojo serve`, connect the Roblox Studio plugin, then play-test. See `docs/research.md` for upstream references and limitations.

## Borrowed Light

A rooftop courier gives her sibling the city's last light and leaps across a gap. The nine-shot short uses original articulated characters and procedural 3D lighting. Its dialogue is captioned, with stereo sound effects and no voice track.

Start with the [production guide](docs/WORKFLOW.md), [independent review](docs/REVIEW.md), [baseline](docs/BASELINE.md) and [tool comparison](docs/CANDIDATES.md). The offline Python renderer runs separately from the Luau game. Native Studio testing remains pending.

```sh
./install.sh
.venv/bin/python studio.py render --size 1080x1920 --out build/vertical
.venv/bin/python tools/proofs.py build/vertical
```
