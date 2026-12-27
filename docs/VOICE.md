# Local takes for Borrowed Light

The delivered caption rehearsal has no synthesized dialogue. The Linux test host exercised PCM ingestion, stems, waveform timing and failure cases using generated noise fixtures. **Apple Silicon inference remains unverified.** No weights are bundled, downloaded or installed by this tool.

## Run both stages from the studio environment

The optional wrapper keeps the speech virtual environment isolated. It uses the activated studio Python for rendering and launches the supplied Kokoro interpreter with Python isolated mode for synthesis. The speech process exits before 3D rendering starts. No extras are installed.

```sh
python tools/voiced.py --python /path/to/kokoro/bin/python --model /path/to/Kokoro-82M-bf16 --out build/voiced
```

The wrapper also accepts KOKORO_PYTHON and looks for the pinned snapshot in the standard HF_HUB_CACHE when --model is omitted. It stores WAVs under build/voiced/takes and the selectable-subtitle master under build/voiced/film/film.mp4. Use --size 270x480 for a proxy. Reusing the folder with another size reuses the takes and invalidates the picture cache. Use a new directory if the performance, cast or script changes. The wrapper refuses to overwrite mismatched takes. The direct two-stage commands below allow a separate audio review before rendering.

## Use a local recording

Use only cleared recordings. Place one signed 16-bit PCM WAV per cue in a separate directory. The default edit needs `rule.wav`, `last.wav`, `gift.wav`, `call.wav`, `answer.wav` and `reply.wav`. Use 8–48 kHz mono or stereo, between 50 ms and the entire cue length, with headroom below full scale. A take starts at its cue's start, including any leading silence. Avoid stereo phase cancellation. The importer downmixes to mono, resamples linearly to 48 kHz, and rejects missing, silent, full-scale or oversized takes. Keep voice files outside source control.

```sh
python studio.py validate --voices ../takes
python studio.py preview --voices ../takes --out ../voiced
python studio.py export --voices ../takes --out ../voiced
```

For an audio-only review, run `python audio.py ../listen --voices ../takes` in a fresh directory. The output includes dialogue and narration WAVs, three effects stems, a peak-normalized mix, SRT, VTT and lip.json. The first and last samples at 2% of each normalized take's peak define its caption. Each 24 fps mouth value uses RMS over 2,000 samples. This tracks syllable energy and rests, without modeling phoneme shapes. Preview the audible performance before approving a final render. Check short captions and sibilants manually.

## Generate in the approved Mac environment

Use an existing native arm64 Mac interpreter isolated with mlx-audio 0.6.13, misaki[en] 0.9.4 and the official en_core_web_sm package. The script checks distribution versions for mlx-audio and misaki and checks for the spaCy package. A missing English extra will still fail at import. From that environment, run the following with an existing local snapshot and a fresh destination.

```sh
python voice.py /absolute/path/to/Kokoro-82M-bf16 ../takes --story story.json
```

The adapter stages only config.json, kokoro-v1_0.safetensors and three voice safetensors from [mlx-community/Kokoro-82M-bf16](https://huggingface.co/mlx-community/Kokoro-82M-bf16/tree/a71e4d38b236d968966a2002c4c895dbd12b1c3c), listed as Apache-2.0. It checks SHA-256 against the config bytes and LFS object digests from that revision, ignoring any pickle files in the source. Allow about 330 MB temporary disk space. Keep Hugging Face offline. The adapter sets its offline environment flags before importing MLX Audio.

The narrator uses am_fenrir, Amber uses af_heart, and Mint uses af_bella. Each line gets at most three attempts at 1.0×, 1.12× and 1.25×. A line that still exceeds its budget stops generation without truncation. The directory is published after all lines pass. The generated takes.json maps each cue ID to its exact text and speaker. The importer checks this manifest if present. For unmanifested recordings it cannot infer the words or speaker from audio.

API review used [mlx-audio 0.6.13](https://pypi.org/project/mlx-audio/0.6.13/) wheel SHA-256 `2d559691548c70a1460f9308ba44cf8c4d2d3c7bf6fbfca81d32b774f6915a12`. Inspected tts/utils.py, utils.py and the Kokoro model and pipeline for local Path loading, voice lookup and generation results. No third-party source was copied.
