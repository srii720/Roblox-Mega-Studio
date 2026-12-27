# Borrowed Light V3 • Local Codex continuation prompt

```text
BORROWED LIGHT — AUTONOMOUS LOCAL M1 CINEMATIC PRODUCTION

You are continuing my existing Roblox Mega Studio cinematic production
project that was previously developed in Codex Cloud.

You are now expected to operate LOCALLY on my actual Apple Silicon
M1 MacBook Air with 8 GB unified memory.

REPOSITORY
https://github.com/srii720/Roblox-Mega-Studio

PREVIOUS DEVELOPMENT HISTORY
PR #1 — Original cinematic production pipeline and Borrowed Light V1.
PR #2 — Improved character animation, expressive facial acting,
lighting, world detail, articulated motion and Kokoro integration.

Both PRs were previously merged. Verify the current repository state.

The previous Cloud environment successfully produced a complete
30-second animated 1080x1920 film at 24 FPS, but could not run my
Apple Silicon Kokoro MLX environment because Cloud was Linux x86_64.

Your mission is to eliminate that limitation and deliver the actual
finished voiced cinematic film.

IMPORTANT
Do not stop after planning.
Do not give me commands to execute when you can execute them yourself.
Inspect, implement, run, debug, render, review, repair and deliver.
Continue autonomously through all feasible phases.
Ask me only when genuinely blocked by permission, missing credentials,
destructive operations or an essential creative decision.

==================================================
PHASE 1 — LOCAL ENVIRONMENT AND REPOSITORY AUDIT
==================================================

Verify that you are executing on my actual Mac.

Inspect:
- uname -m
- sw_vers
- system_profiler SPHardwareDataType
- available memory
- disk space
- Python installations
- existing virtual environments
- installed FFmpeg and ffprobe
- Homebrew locations
- Metal and OpenGL availability
- existing Kokoro MLX installation
- existing animation and production skills

Inspect the repository and read all relevant documentation,
particularly:

AGENTS.md
SKILL.md
README.md
docs/WORKFLOW.md
docs/VOICE.md
docs/REVIEW.md
docs/REVIEW_V2.md
docs/REFERENCE_ANALYSIS.md
docs/CANDIDATES.md

Inspect the actual implementations:

studio.py
render.py
stage.py
acting.py
audio.py
voice.py
story.json
tools/voiced.py
tools/proofs.py
tools/art.py
requirements.txt
install.sh
tests/

Verify Git status and remote state.

Preserve all local changes and approved assets.
Never reset, overwrite, delete or force-push my existing work.

Safely synchronize with the latest main where possible.

Create a dedicated feature branch named:

cinematic/borrowed-light-v3-voiced

Establish a baseline by running existing tests and inspecting
the previous film if available.

==================================================
PHASE 2 — FIND AND VERIFY MY EXISTING KOKORO MLX
==================================================

I already have an approved Kokoro MLX setup on this Mac.

FIND IT FIRST.

Inspect relevant project directories, existing Python virtual
environments, installed local skills, uv environments, Hugging Face
cache locations and standard local developer directories.

Do not scan unrelated private documents or expose credentials.

The approved configuration is:

- Apple Silicon native execution
- mlx-audio==0.6.13
- misaki[en]==0.9.4
- Official English spaCy model when needed
- mlx-community/Kokoro-82M-bf16
- Safe model weights

Prefer my existing working isolated installation.

Do not blindly reinstall dependencies.
Do not modify my global Python environment.
Do not damage other projects or functioning voice environments.
Do not install unrelated models or optional system packages.
Do not use unsafe pickle weights.
Do not use paid APIs, cloud voice services or external TTS providers.
Do not substitute macOS say, synthetic test tones or another model
for genuine Kokoro speech.

If the existing environment is incompatible, diagnose the actual
problem. Only create an isolated replacement using my approved
configuration if necessary and permitted.

Verify the actual model files, voice packs and package versions.

Inspect the existing voice.py and tools/voiced.py implementation
against the real installed API.

Repair incompatibilities, including model loading, local snapshot
paths, safe weight validation, cache discovery, Python interpreter
selection, voice file locations and generation parameters.

Do not weaken model integrity checks merely to make loading work.

Generate a short genuine Kokoro speech test using the approved
existing installation.

Inspect the waveform and verify that the speech is audible,
intelligible and correctly pronounced before continuing.

==================================================
PHASE 3 — ACTUAL CHARACTER VOICE PRODUCTION
==================================================

Preserve the original story, characters and emotional arc of
Borrowed Light.

The approved story is about Amber and Mint in a city where
every jump costs one light.

Use story.json as the canonical screenplay.

Generate actual spoken performances for all six existing cues,
including narration and dialogue.

Current expected lines:

Narrator:
"In our city, every jump costs one light."

Mint:
"But that's your last one."

Amber:
"Then keep it safe for me."

Mint:
"Amber?"

Mint:
"You can have mine."

Amber:
"I only needed one."

Verify these against the latest repository screenplay before
generating.

Use distinct consistent voice identities.

Start with the existing configured voices if available:

Narrator — am_fenrir
Amber — af_heart
Mint — af_bella

Audition available approved local Kokoro voice packs when useful.

Direct the performances:

Narrator:
Commanding, cinematic, intriguing, immediately engaging.

Amber:
Protective, confident, emotionally restrained, reassuring,
vulnerable on the final line.

Mint:
Gentle, concerned, expressive, frightened during the apparent
loss and hopeful during the resolution.

Avoid robotic delivery, excessively fast speech, unnatural
syllables and identical emotional delivery.

Experiment with punctuation, phrasing, controlled pauses,
voice speed and available supported controls.

Generate multiple takes where useful and select the strongest
actual result.

Do not claim Kokoro supports emotional controls it does not
actually provide.

Preserve dry original WAV takes separately.

Use stable filenames and manifests for all generated takes.

==================================================
PHASE 4 — WAVEFORM-DRIVEN FACIAL ANIMATION
==================================================

Replace the previous caption-only mouth animation with actual
speech-driven animation.

Use real generated audio timing.

Implement or improve:

- Speech onset and offset detection.
- Per-frame speech energy envelopes.
- Smooth jaw movement.
- Natural closed-mouth intervals.
- Syllable-level articulation.
- Appropriate mouth width and opening.
- Viseme approximations where reliably possible.
- Emotional eyebrows.
- Eye direction and gaze changes.
- Natural blinking.
- Head anticipation.
- Listening reactions.
- Breathing and shoulder movement.
- Subtle posture changes during dialogue.

Do not animate the narrator through Amber or Mint.

Only the speaking character should articulate the current line,
except for intentional silent emotional reactions.

Prevent mouth chatter during silence.

Avoid extreme mouth opening and mechanical oscillation.

Check that the facial geometry does not clip through hair,
scarves, clothing or the light prop.

Improve the performance using the actual spoken delivery.

Keep the final duration at 30 seconds where practical.
Preserve the existing screenplay and timing unless measured
speech duration requires a justified editorial adjustment.

==================================================
PHASE 5 — VISUAL QUALITY IMPROVEMENTS
==================================================

Use Borrowed Light V2 as the visual baseline.

Preserve its established original designs and world.

Improve genuine 3D performance and visual storytelling.

Focus particularly on:

1. Amber's foot planting, weight transfer and running.
2. Natural arm and leg movement.
3. Hand contact during the light exchange.
4. The light sitting convincingly inside the hands.
5. Mint's worried expression and emotional reaction.
6. Amber's anticipation before jumping.
7. Readable airborne body mechanics.
8. Landing compression, recovery and balance.
9. Cloth and scarf follow-through.
10. The emotional payoff when Amber's badge relights.

Address documented V2 limitations:

- Brief gem and jaw overlap near 20.5 seconds.
- Repeated skyline patterns.
- Any remaining foot sliding.
- Simplistic hand articulation.
- Overly mechanical facial expressions.
- Any distracting clipping or unintended occlusion.

Improve lighting, world detail, materials, atmospheric depth,
contact shadows, controlled bloom and cinematic composition where
feasible on this hardware.

Do not replace the film with a slideshow.
Do not replace true 3D animation with image warping.
Do not use heavy effects to conceal weak movement.

Prioritize visible improvements over adding more features.

==================================================
PHASE 6 — APPLE SILICON RENDERER COMPATIBILITY
==================================================

The previous renderer was verified on Linux using ModernGL/EGL
and llvmpipe.

Verify its real behavior on macOS Apple Silicon.

Inspect:

- Native arm64 Python execution.
- ModernGL and glcontext compatibility.
- OpenGL context creation on macOS.
- Shader compilation and GLSL compatibility.
- Framebuffer and texture compatibility.
- Shadow map behavior.
- FFmpeg encoding.
- Correct color and orientation.
- Video frame timing.
- Memory pressure.

Fix the rendering backend if necessary.

Do not assume the Linux EGL backend works on macOS.

Prefer a functional lightweight native renderer using existing
approved dependencies.

Avoid unnecessary rewrites unless a real compatibility problem
requires one.

Perform actual smoke renders before attempting the full film.

==================================================
PHASE 7 — CINEMATIC SOUND DESIGN
==================================================

Combine the real Kokoro performances with the existing original
sound design.

Create and preserve individual stems:

- Narration.
- Amber dialogue.
- Mint dialogue.
- Environmental ambience.
- Footsteps.
- Clothing and physical interaction.
- Mechanical and city sounds.
- Power effects.
- Final mixed soundtrack.

Improve synchronization with visible action.

Keep dialogue intelligible above sound effects.

Use appropriate gain, equalization, ducking, compression and limiting only
where needed.

Preserve dramatic silence.

Do not use copyrighted music or unauthorized external assets.

Do not add any unapproved external audio generation service.

Check actual integrated loudness, true peak, clipping, silence,
channel balance and dialogue intelligibility.

Aim for a comfortable online playback level around -16 LUFS
where appropriate, with true peak below -1 dBTP.

Do not sacrifice dialogue quality to reach a numerical target.

==================================================
PHASE 8 — ACTUAL RENDER AND RESOURCE MANAGEMENT
==================================================

This Mac has 8 GB unified memory.

Use sequential jobs and resource-aware rendering.

Do not run multiple heavy renders simultaneously.

Release the Kokoro MLX model from memory before beginning
the intensive 3D rendering process.

Use project-local output directories and resumable rendering.

Preserve previous renders.

Create a new production directory:

build/borrowed-light-v3/

Produce:

1. A low-resolution performance preview.
2. A short voiced facial acting benchmark.
3. A 720p vertical full-length preview.
4. The final 1080x1920 vertical film.
5. A selectable-subtitle master.
6. A burned-in caption version.
7. A clean version without captions.
8. Individual audio stems.
9. Individual rendered shots.
10. SRT and VTT subtitles.
11. A storyboard and contact sheet.
12. A render and production handoff manifest.

Final video requirements:

- Duration: 30 seconds.
- Resolution: 1080x1920.
- Aspect ratio: 9:16.
- Frame rate: 24 fps or a justified alternative.
- Actual 3D animated geometry.
- Genuine Kokoro narration and dialogue.
- H.264 MP4.
- High-quality stereo audio.

Use existing CLI commands whenever possible.

Inspect tools/voiced.py and adapt the following invocation to
the actual discovered local paths:

python tools/voiced.py \
  --python /actual/path/to/kokoro/environment/bin/python \
  --model /actual/path/to/Kokoro-82M-bf16 \
  --out build/borrowed-light-v3 \
  --size 1080x1920

Determine the real paths yourself.

Do not ask me to manually discover them.

Repair the CLI and workflow if anything fails.

==================================================
PHASE 9 — INDEPENDENT REVIEW AND SELF-REPAIR
==================================================

Use independent agents where supported.

Assign separate responsibilities for:

- Kokoro integration and voice direction.
- Character animation and acting.
- Rendering and Mac compatibility.
- Independent visual and audio criticism.
- Testing and release verification.

Keep heavyweight rendering sequential even when using parallel
agents for analysis.

The critic must inspect the actual decoded video and audio.

Compare V2 and V3 at corresponding timestamps.

Review especially:

00.00–03.00 — Opening hook and narrator.
03.00–06.00 — Mint's concern.
06.00–09.00 — Physical light exchange.
09.00–13.00 — Running and anticipation.
13.00–17.00 — Jump and power depletion.
17.00–20.00 — Landing and emotional reaction.
20.00–22.00 — Mint's answer.
22.00–26.00 — City relighting.
26.00–30.00 — Amber's emotional resolution.

Inspect actual motion sequences rather than isolated screenshots
alone.

Check:

- Dialogue pronunciation.
- Facial acting.
- Mouth synchronization.
- Silent listening behavior.
- Hand contact.
- Foot planting.
- Physical weight.
- Character continuity.
- Animation smoothness.
- Lighting.
- Camera framing.
- VFX readability.
- Sound synchronization.
- Emotional impact.
- Caption placement.
- Export integrity.

Document problems with exact timestamps and likely source files.

Fix the weakest parts.

Selectively rerender affected shots.

Perform at least one meaningful review-and-repair cycle whenever
defects are found, with a bounded retry policy.

Do not invent quality scores or claim playback that was not
actually performed.

==================================================
PHASE 10 — ENGINEERING AND RELEASE
==================================================

Run the complete existing test suite.

Add tests for newly implemented functionality.

Specifically verify:

- Real Kokoro adapter behavior.
- Approved package version handling.
- Voice asset identity.
- Correct waveform alignment.
- Facial animation envelopes.
- Mouth closure during silence.
- Speaker isolation.
- Audio normalization.
- Caption synchronization.
- Frame timing.
- Renderer compatibility.
- Cache invalidation.
- Resume behavior.
- Complete media export.

Update documentation with actual M1 installation paths using
portable examples, not private machine-specific information.

Do not commit credentials, private paths, models, generated voice
weights, private recordings or large rendered media files.

Commit verified changes through meaningful commits.

Push the feature branch and submit a new pull request targeting
main, referencing PR #2.

Include:

- Summary of improvements.
- Actual verification results.
- M1 performance measurements.
- Rendering duration.
- Memory behavior.
- Known limitations.
- Reproduction commands.
- Before/after comparison.
- Voice and animation validation.

Monitor GitHub Actions and repair failures where feasible.

Do not overwrite main or force-push.

==================================================
FINAL DELIVERY
==================================================

At completion provide direct local paths or clickable links to:

1. Final voiced Borrowed Light V3 MP4.
2. Captioned version.
3. Clean version.
4. Individual dialogue and narration WAV files.
5. Editable production package.
6. Comparison contact sheet.
7. QA and independent review report.
8. Updated GitHub pull request.

Clearly distinguish completed work from outstanding limitations.

Do not claim completion until the actual voiced video exists,
has been decoded and has passed technical and artistic review.

Do not finish with a plan.
Do not merely explain what could be improved.
Do not ask me to execute routine commands.

START NOW.

Inspect the local Mac, locate my existing approved Kokoro MLX
installation, verify the repository, generate actual speech,
synchronize the character performances, render the complete film,
review it, fix defects and submit the verified changes.
```
