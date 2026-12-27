# Borrowed Light · independent visual review

The reviewer authored the effects track and timed text, independently of the 3D implementation. Audio measurements below are self-checks. These grades apply to the **vertical proof**, not an unobserved long-form or horizontal render.

## Material inspected

- Initial 288 × 512 H.264 proxy, 24 fps. Decoded the whole 30 seconds with FFmpeg, reviewed a contact sheet at 0.5 s intervals and examined the transfer at 8 fps from 5.85 s and all 12 consecutive frames from 10.00 s. Also inspected 16 time-selected staging images.
- After feedback, rendered 18 fresh 216 × 384 frames from the revised scene covering the opening, a run cycle, takeoff, midair poses, landing, skyline and smile. This review does not certify the final encode or its subtitles.
- No direct playback comparison with the requested reference films was possible. The comparison is against the shot intent and the first proxy.

## Findings and repair check

| Time | Priority | Initial observation | Revised image check |
| --- | --- | --- | --- |
| 00.00 | Medium | Both siblings open with closed eyes. | Offset blink clocks in render.py expose both faces immediately. |
| 05.85–06.85 | Preserve | The light rolls between two touching palms. The insert briefly hides the speakers but makes the transfer legible. | Keep the framing. The hands are posed to a common target, without finger articulation. |
| 09.00–13.00 | High | The low boot advances against the moving tiles during stance. | The new actor cycle subtracts 0.75 stage units over each 0.25 s stance, matching steady travel. Samples at 10.00–10.33 show alternating lift. The acceleration and turn can still slide. |
| 13.00–17.00 | High | The jump holds almost one silhouette. The headphones stay yellow, leaving the price of jumping ambiguous. | Changing knee and arm positions break up the arc. The ear light goes dark, stays dark on landing, and is lit again by the last reaction. From a distance the light is quite small. |
| 22.00–25.95 | High | The camera loses Mint and centers a roof with no character. | The higher crane keeps the raised light visible at lower left as windows brighten. The repeated towers and simultaneous change still read more like sunrise than a traveling wave. |
| 26.00–30.00 | Medium | The push-in crowds the hair and chin. | The revised 28 s frame leaves room above the fringe and includes the relit chest badge. |

## Assessment

**Strong** means clear at proxy size. **Partial** indicates a visible limitation. **Missing** means the necessary evidence or feature is absent.

| Area | Grade | Evidence |
| --- | --- | --- |
| Design and continuity | Strong | Teal cap and amber scarf keep the siblings distinct through scale changes. |
| World depth | Partial | Roof edges, parallax, distant towers and mist sell the gap. Sparse rooftops and similar windows limit variety. |
| Physical animation | Partial | Hand contact and compressed landing read. The limbs stretch to targets and rectangular contact patches lack soft shadows. |
| Facial acting | Partial | Mint's tilted brows at 4 s and Amber's upturned mouth at 28 s sell the change of mood. |
| Speech and lip sync | Missing | Mouth motion follows text intervals, without a speech waveform or phonemes. |
| Cinematography | Strong | Palm insert and jump pullback explain scale. The tracking shot briefly obscures Mint around 10 s. |
| Action and effects | Partial | The trail makes direction easy to read. Head and arm silhouettes overlap during portions of the leap. |
| Narrative pacing | Partial | Transfer, pause after impact and reply form a clear exchange. The opening rule depends on captions. |
| Audio and editing | Partial | Separate effects mix measured −21.8 LUFS integrated and −1.4 dBTP. Impact at 17 s precedes the quiet call. The reviewed video proxy itself has no audio. |
| Proxy integrity | Strong | 720 decoded frames. No FFmpeg blackdetect (0.04 s, threshold 0.10) or freezedetect (−50 dB, 0.33 s) events. |
| Device performance | Missing | No M1 hardware measurements. Decode speed on the review host cannot establish render speed on a Mac. |

One repair round addressed the high priority visual issues in sampled frames. Before scaling to an episode, prioritize a second review with actual speech, inspect the contact transition at full resolution and test a spatial window-light wave in stage.py. Stop after a second repair pass if those checks still fail and record unresolved issues.
