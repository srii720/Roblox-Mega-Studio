# Rooftop studio

Read SKILL.md and docs/WORKFLOW.md for production. Keep the native Luau game
in src/ independent from the local Python film tools. story.json supplies
seconds, stage.py owns drawing, render.py owns action, audio.py owns sound
and text, studio.py owns scheduling and export. Use 24 fps half-open frame
ranges and stable character IDs. Keep the canonical skill and both project
copies identical. Run python -m unittest discover -s tests and render a
short sample before shipping scene changes. Record actual platform limits.
