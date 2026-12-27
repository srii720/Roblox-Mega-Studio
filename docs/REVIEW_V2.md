# Borrowed Light · second visual review

I reviewed the decoded picture independently of the renderer and sound implementation. I sampled the original captioned 1080 × 1920 master at one frame per second, then checked 28 frame positions selected for contact, actor silhouettes and the reveal. Times below use a zero-based 24 fps clock. The original master has SHA-256 prefix `b0c7d2f8e8b6`. FFprobe reported 30.00 s each of H.264 and stereo AAC. FFmpeg measured −21.8 LUFS integrated, 11.5 LU loudness range and −1.5 dB true peak. These measurements cannot establish speech quality. This review does not certify the Mac workflow.

## Original master

| Time (s) | Priority | Observed result and likely source |
|---|---|---|
| 0.25–2.50 | High | The orange and teal costumes read at phone size. The light peeks around Amber’s side and almost disappears at 2.50. The opening caption carries the rule by itself. Move the presenting hand clear of the coat in render.py. |
| 4.00–7.00 | Preserve | Mint’s inner brows rise and head tilts. The insert shows a shared edge between both block palms at 6.25 and the light moving to Mint by 7.00. |
| 8.00–9.25 | Medium | Amber drifts toward the lens with both boots down before breaking into a run. In render.py, the sideways root translation starts before the run cycle. Begin the weight shift and stepping together. |
| 12.92–16.92 | High | The earpiece darkens between 12.92 and 13.13 as the camera cuts wide. The persistent yellow trail still suggests full power. Let a single discharge decay so the cost is legible. |
| 17.13–19.33 | Medium | The compressed knees recover slowly, holding tension. “Amber?” appears over Amber’s back without an audible speaker. Identify the offscreen speaker in the caption while speech is unavailable. |
| 20.50–21.58 | High | The gem touches Mint’s cheek and hat in projection, making the hand hard to separate from the face. Adjust the wrist target or camera in render.py. |
| 22.08–25.75 | High | Repeated towers gain lit windows across the whole skyline while the sky changes color. The stage.py shader uses one global dawn value. Delay each block by its distance from Mint to show the chain reaction. |
| 26.50–29.75 | Medium | Amber’s badge is already yellow on the return cut. The smile works, but the relight occurs offscreen. Hold the badge dark for the first frames of this shot and let the light motivate the reaction. |

## Revised 270 × 480 silent draft

Decoded the complete 30 s H.264 preview (`81b87b1fbd74`) to sample the same 28 positions. Additional 8–12 fps strips cover the turn, landing, expansion and response. This pass evaluates staging without dialogue, sound or captions.

- **Clearer acting and contact.** At 0.25 and 2.50 the raised light reads against a dark background. At 4.00 Mint draws a fist toward the chest, then cups the gift with two hands by 8.00. The lifted gem briefly touches the cheek in projection at 21.00 but clears it by 21.58.
- **Readable action.** At 8.13–8.75 Amber steps into the turn, though the left frame edge cuts into the actor. The discharge at 13.13 and extinguished trail at 14.50 communicate a spent charge. The impact at 17.13 scatters debris around the boots. The shoulder and head leave little room on the right at 17.25. The cut to Mint at 18.50 clarifies who calls out.
- **Stronger depth and cause.** A train passes below the jump at 14.50–15.75. Lit foreground buildings lead distant ones at 23.21. The badge switches on between 26.42 and 26.58 in the close-up, as Amber glances down. The closing smile reads as confident, with sharply angled brows.
- **Repair request.** At 22.04–22.29 an expanding gold ring projects as solid bars across the hat and temporarily covers an eye at 22.21. Thin or fade the near arc in render.py. Widen the end of the exchange to give Amber more room before the cut.

## Final master verification

I decoded the revised 1080 × 1920 film (`film.mp4`, SHA-256 prefix `d01f49667f92`) and inspected the same 28 frame positions. I also reviewed 4 fps samples from the end of shot 3 and shots 6, 7 and 9, plus 16 selected frames of shot 8 including the first ten consecutive frames.

| Area | Result | Evidence and remaining limits |
|---|---|---|
| Character art and continuity | Strong | Scarf, cap, accented headphones and badge remain identifiable through distance changes. |
| Performance and framing | Improved | Both heads and boots fit at 8.50 and 8.92. At 17.13 the crouch fits inside the right edge. Softer brows, lowered hand and a blink near 29.38 sell the release of tension. |
| Physical movement | Partial | Alternating steps and landing compression read. The block hands meet at the exchange. Perspective can still obscure the contact, especially at 20.50 when the lifted gem aligns with Mint’s jaw. No frame-by-frame proof of fixed limb lengths. |
| World depth, action and effects | Strong | Train and skyline establish separate depth planes. The arc clears Mint’s eyes across 22.00–22.38. The stepped tower lights ahead of the distant towers, followed by the sky. Repeated window grids remain visible. |
| Story and pacing | Improved | The relight now happens in view after the skyline cue. The exact jump rule still depends on text. |
| Sound and speech | Partial | Final AAC measured −21.8 LUFS integrated and −1.5 dB true peak. The effects mix contains no spoken performances. Mouth movement in this export cannot demonstrate speech sync. |
| Export | Pass on Linux | FFprobe reported 720 H.264 frames at 24 fps, 30.00 s of picture and audio, and a mov_text track ending at 29.50 s. The visual comparison used the picture stream alone. |

The second pass resolves the major framing and occlusion findings. Keep this master as the visual baseline. Reassess dialogue delivery against recorded speech before extending the story.
