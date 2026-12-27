---
name: rooftop-film
description: Render and verify the Borrowed Light rooftop 3D film, edit its shot cues, or resume an interrupted shot build.
---

Work from the repository root. Read docs/WORKFLOW.md. Establish the approved
screenplay path, output folder, orientation and budget. Preserve approved
assets. Validate the cast, exact shot boundaries and gesture timing before
rendering. Changes to action require editing the 3D choreography in render.py.

Run python studio.py doctor, then validate and storyboard. Preview the
changed shot with --shot before a full render. Keep one job active at a time.
Use handoff.json and resume after interruption. Review decoded frames for
contacts, silhouette, direction and cue sync. Run qa after export. Allow
two targeted repair attempts per defect and record anything unresolved.

Keep media local. Never upload references or generated films, install
voice models or start expensive long-form jobs without explicit approval.
Report actual render settings, missing voices and untested platforms.

For voice production read docs/VOICE.md. Use tools/voiced.py with the approved
isolated Apple Silicon environment, or pass cleared takes via --voices to
studio.py. Use --voices again when resuming. Keep all WAVs and weights local.
Check the spoken take against the script and verify the aligned captions.
Without approved takes, label the output as a caption rehearsal.
