---
name: muse-video-2-prompts
description: "Writes prompts for Meta's Muse Video 2 (launched 16 Dec 2026; APIMart model muse-video-2-ext, clips of 4 to 30 s, 720p, native sound and lip sync) and runs them: one English prompt built on an 8-block skeleton, the right mode (text, first frame or references), a lint that catches the usual mistakes before you spend, the real cost, a generate command for your own APIMart account, and a fix table for bad takes. Use it when someone says \"write a Muse Video 2 prompt\", \"Muse prompt\", \"prompt for Meta's video model\", wants dialogue with lip sync from a photo, a multi-shot clip with hard cuts, an archive or animation look, or needs to fix a take (lost face, wrong words, invented music, stray text). Not for Muse Video 1 (2 to 10 s clips), Muse Image, or other video models."
---

# Muse Video 2 prompts

Turn an idea, a photo or a shot list into ONE English prompt for Muse Video 2, with the mode, the settings and the real cost. Then lint it, optionally generate it on the user's own APIMart account, and check the take.

What this adds over reading Meta's guide: an 8-block skeleton that was tested on real clips, ten filled templates, a linter that knows the model's failure modes, exact settings and cost, and a table of fixes with the one change that cures each. Everything it knows is in `references/` and `library/`.

## Which model (read first)
Muse Video 2 = launched 16 Dec 2026, id `muse-video-2-ext` at APIMart. If a source talks about clips of 2 to 10 s, 9 images, a July preview or `muse-video-ext`, it describes Muse Video 1: discard it. Muse Image is a still model. Do not promise features only Meta's own API has (reference audio or video, editing, extending): APIMart does not offer them.

## Install
```
bash install.sh
```
Python 3.9 or newer, nothing else needed. `ffmpeg` is optional (it is used to check a finished clip). To generate, put your key in the shell: `export APIMART_API_KEY=...` (never write it in a file).

## How to run it
When the user asks for a prompt, Claude does this, in order:

1. **Gate.** Is it Muse Video 2 (not Muse 1 or Muse Image)? Does a person's face have to match a photo? If yes, the mode is `frame`.
2. **Read** `references/templates.md` (the skeleton and the rules), and `references/engine.md` if the user asks what the model accepts. To fix a take, read `references/fixes.md`.
3. **Pick the mode.** Text only; `frame` (one photo becomes the first frame, keeps faces, outfits and a given set); `reference` (1 to 10 images used as references: places, objects, product sheets). Say the mode out loud.
4. **Start from a template** when one fits: `python3 scripts/muse.py template list`, then `python3 scripts/muse.py template show <id> --out prompt.txt`. Swap the subject, keep the structure. Keep the user's own words; do not rewrite them into something fancier.
5. **Write** with the 8 blocks: scene, lighting and colour, camera and lens, film texture, acting, image references, timed shots, sound and locks. Fixed things first, movement after.
6. **Lint:** `python3 scripts/muse.py check prompt.txt --seconds 8 --mode frame --images 1` (leave `--mode` out for a text-only prompt). SERIOUS means fix before anything else. Read the warnings and fix those that apply.
7. **Say the cost and wait for a yes** if the user wants to generate: `python3 scripts/muse.py cost --seconds 8` (an 8 s clip is $0.10). Generating spends the user's APIMart balance.
8. **Generate:** `python3 scripts/muse.py generate out.mp4 --seconds 8 --ratio 9:16 --prompt-file prompt.txt --mode frame --image photo.png`. This is a dry run until `--yes` is added, so show the dry run first, then repeat with `--yes` after the user agrees. A clip still rendering can be picked up with `python3 scripts/muse.py status TASK_ID --out out.mp4`.
9. **Check the take:** `python3 scripts/muse.py verify out.mp4` makes a contact sheet (one frame per second) and an audio file. Look at the sheet with your own eyes, transcribe the audio (any speech-to-text; for example `pip install openai-whisper`), compare the words with the script. Do not call a clip good without both. Judge a prompt over several takes, not one.
10. **Deliver** in the format below. Nothing is published or sent anywhere.

To see the whole flow with nothing spent and no key: `python3 scripts/muse.py example`. To check the skill works on this machine: `python3 scripts/selftest.py`.

## How to judge the result
- Frame mode: same face, outfit and room in every frame of the contact sheet. In shots after a hard cut, the same outfit and glasses were named again.
- Dialogue: each line comes out word for word, spoken once, and the mouth stops when the line ends. Under about 3 words per second.
- No music, no invented text, no cut you did not ask for. If any appears, use the row of `references/fixes.md` with that symptom and change ONE thing.
- Test a fix on one take before you spend on a batch. Two failures of the same kind: change the approach (another mode or another engine), do not insist.
- Public texts that go with the clip (title, caption) are written separately; do not put production notes in the prompt.

## Delivery format
1. One line if something matters (wrong mode, a content-safety risk).
2. File order: `frame = photo.png` or `reference: @Image1 = person, @Image2 = place`.
3. The prompt, in one English code block.
4. Settings: `model: muse-video-2-ext`, mode (`frame` or `reference`, none for text), `duration`, `resolution: 720p`, `aspect_ratio`, sound always on, no seed, no negative prompt, no last frame. With dialogue: say the model may change a word, so the take is checked against the script.
5. Cost: `Total: $0.10 (8 s at 720p). Launch it?`
6. One short offer of one adjustment.

## Files
| Path | What it is |
|---|---|
| `scripts/muse.py` | the engine: check, cost, template, generate, status, verify, example |
| `skill.json` | name, version and the phrase that triggers the skill |
| `scripts/selftest.py` | offline test of every command: `python3 scripts/selftest.py` |
| `library/templates.json` | ten filled prompt templates (four tested, six from Meta and creator examples), each with mode, length and ratio |
| `references/templates.md` | the 8-block skeleton, dialogue, length, mode choice |
| `references/engine.md` | what Muse Video 2 accepts at APIMart, price, strengths and limits |
| `references/fixes.md` | symptom, cause and the one change, for nineteen known failures |
| `references/sources.md` | where each fact comes from and how sure it is |
