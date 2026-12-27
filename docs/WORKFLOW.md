# Producing Borrowed Light

Use Python 3.12, a working OpenGL 3.3 context (EGL on Linux), ffprobe and
FFmpeg with libx264 and AAC. Review install.sh first. It creates a local
virtual environment and installs only binary wheels. Missing wheels, GL
or FFmpeg are hard blockers. No external model or account is needed.
The Linux doctor detected llvmpipe and an 8 GiB cgroup limit. Mac context
creation, hardware acceleration, wheel availability and thermal behavior
on M1 remain unverified. Run one job at a time and inspect a small shot first.

```sh
./install.sh
. .venv/bin/activate
python studio.py doctor
python studio.py validate
python studio.py storyboard --out build/draft
python studio.py preview --out build/draft --shot 1 --size 160x90
python studio.py resume --out build/draft
python studio.py qa --out build/draft
python -m unittest discover -s tests
```

The storyboard is a text shot list with cues. The renderer constructs the
geometry in memory each run. Review the proxy before a larger build.
Default preview is 1280×720, render is 1920×1080. The size controls the
actual 3D camera. Inspect both orientations separately.

```sh
python studio.py render --out build/short --size 720x1280
python studio.py repair --out build/short --shot 3
python studio.py export --out build/short
python studio.py qa --media build/short/film.mp4
```

A shot-only command produces silent video. Use resume to finish missing
shots and export. Export alone requires a complete current cache. It
rebuilds stems, AAC and selectable default MP4 subtitles from source,
then checks the encoded caption times, 720 decoded frames, frame rate,
audio duration, sample peak and suspected black or frozen frames. A failed
check leaves the previous export in place. Read the current handoff before
sharing. The black and freeze checks use small grayscale frames and can
flag intentional holds. Inspect those frames and listen to the mix. These
checks cannot certify acting, true peak, foot contact or aesthetic quality.

## Revisions and handoff

Run `python studio.py init --out build/v2` once to copy the sample.
Pass `--story build/v2/story.json --out build/v2` on every subsequent
production command for that revision. Stable cast IDs and fixed shot
boundaries bind the cues to the performance. Dialogue edits drive mouth
timing and subtitles. Editing prose alone does not animate new actions.
For a new premise, first write a rule, visible cost, choice and payoff,
then get script approval. Adapt render.py, audio.py and the validation
contract for new choreography. The optional [local voice path](VOICE.md) supports the approved Kokoro snapshot. Automatic text-to-film conversion, mesh conversion and archive extraction are outside this build.

Use a dedicated trusted output directory per version and orientation.
Copy source, story and the entire output folder to continue elsewhere.
The schemas in schemas/ document story and handoff version 1. Frames
are zero-based with exclusive ends. The handoff records relative files,
source and dependency fingerprints, timings and SHA-256 checksums.
Resume verifies each file and skips matching shots. Any Python source,
dependency version, FFmpeg version, screenplay or size change conservatively
invalidates all shots. GPU and driver changes are not tracked. Use a fresh
folder when changing hardware. Each completed shot and manifest is
atomically replaced. The whole batch is not transactional. Never run
concurrent writers or assume an old film.mp4 represents a pending build.
After two unsuccessful targeted repairs, document the defect and stop.

## Agent discovery

The canonical SKILL.md is copied into .agents/skills/rooftop-film/
for [Codex](https://developers.openai.com/codex/skills/) and
[Antigravity](https://antigravity.google/docs/skills) and into
.claude/skills/rooftop-film/ for
[Claude Code](https://code.claude.com/docs/en/skills).
Official project paths were checked and tests compare file contents.
Host discovery and invocation remain unverified. Use the CLI from the
repository root if the agent does not load the skill. For personal use,
copy the skill folder to ~/.agents/skills/ for Codex, ~/.claude/skills/
for Claude Code or ~/.gemini/config/skills/ for Antigravity. Keep the
repository available, since the skill refers to its local files.

## Long-form planning template

Use this as an editable outline for a nine-minute episode. Expand each row
into 20–35 second developments. This outline has no automated render path.

| Seconds | Dramatic task | Continuity check |
|---|---|---|
| 0–60 | Show the rule and its first loss | Establish who holds each light |
| 60–150 | Give each sibling a conflicting need | Record what each knows |
| 150–240 | Attempt a crossing and fail | Keep the cost visible |
| 240–330 | Discover a loophole and test it | Preserve geography and witnesses |
| 330–420 | Force a choice between safety and trust | Motivate the change of plan |
| 420–510 | Pay the cost in a continuous action | Show each contact and reaction |
| 510–540 | Resolve the relationship | Log remaining lights for next time |

For each shot record ID, in/out, blocking, expression, lens, movement,
lighting, dialogue, sound, transition and outgoing state. Get explicit
approval on the animatic before starting an expensive episode render.

## Art, planning and local review

The art utility accepts a bounded PNG as a reference thumbnail. It never executes input or extracts archives. The outline command writes an editorial template, with intentional blanks for approval. See docs/episode.json. The two sheet commands evaluate the same rigs and world as production. Keep camera and facial pose edits in render.py. stage.py owns instancing, shader light falloff and projection. The cut list uses seconds and render intervals use half-open frame numbers.

```sh
python tools/art.py outline --minutes 9 --premise "The last light belongs to two siblings." --out build/plan
python tools/art.py reference --png approved.png --out build/references
python tools/art.py build-assets --out build/art
python tools/art.py boards --out build/art
python studio.py render --size 1080x1920 --out build/vertical
python tools/proofs.py build/vertical
```

The last command requires FFmpeg with libass and a local sans font. It overwrites derived review copies in the designated output directory. It burns English subtitles into Borrowed-Light.mp4 and exports a ten-second horizontal flythrough and two eleven-second vertical excerpts. Use the selectable tracks on film.mp4 to change subtitle rendering. The default rehearsal uses captions and cue-based facial animation. Adding --voices to studio.py binds mouth opening and captions to the measured waveforms. The selectable subtitle timing is checked after encoding.

## Tested scope

The first Linux CPU render under EGL took 134 seconds for nine shots including mux and QA. The initial repository had no render command. This is a single production scene. No M1 or native Studio certification, full physics, general IK, retargeting, crowds, cinematic quality tiers, unrestricted format conversion or automatic long-form filmmaking. An older character visibly loses her headphone light at takeoff. In the second edit the badge comes back on during the last shot. Window illumination travels from Mint across the city. A directional depth pass casts shadows across the roof and both performers. Compare REVIEW.md and REVIEW_V2.md for the two review passes. Preserve renders outside Git.

## Runtime licenses

Original code, choreography, models, captions and effects were built here. No third-party character packs, music, source snippets or voice weights are bundled. Pinned direct dependencies are ModernGL and glcontext (MIT), NumPy and SciPy (BSD-3-Clause with additional bundled library notices). Consult installed wheel notices for redistribution. FFmpeg and ffprobe are invoked as separate executables. The tested encoder uses libx264 and a GPL-enabled FFmpeg build. OpenGL, font and driver licenses depend on the host.
