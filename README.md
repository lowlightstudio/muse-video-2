# Muse Video 2 prompts

A skill for Claude Code that writes, checks and runs prompts for Meta's Muse Video 2 (APIMart model `muse-video-2-ext`).

It gives Claude an 8-block prompt skeleton tested on real clips, ten filled templates (talking to camera, hard-cut multi-shot, held-back acting, camera moves, long takes, archive look, animation, product ad, exact signs, person in a place), a linter that catches the model's known failure modes before you spend, the cost, a generate command for your own APIMart account, and a table of fixes for bad takes.

## Install

```
bash install.sh
```

Needs Python 3.9 or newer. `ffmpeg` is optional (used to check a finished clip).

## Use

In Claude Code, just ask: *"write a Muse Video 2 prompt for a host talking to camera in a 1990s TV studio"*.

You can also run the engine yourself:

```
python3 scripts/muse.py template list
python3 scripts/muse.py check prompt.txt --seconds 8 --mode frame --images 1
python3 scripts/muse.py cost --seconds 8
python3 scripts/muse.py generate out.mp4 --seconds 8 --ratio 9:16 --prompt-file prompt.txt --mode frame --image photo.png
```

`generate` is a dry run until you add `--yes`. To really generate, put your own APIMart key in the shell (`export APIMART_API_KEY=...`). Nothing is stored and nothing is sent anywhere except to APIMart when you say yes.

To see the whole flow offline with nothing spent: `python3 scripts/muse.py example`. To test the skill on your machine: `python3 scripts/selftest.py`.

A clip costs $0.012 per second at 720p (8 s is $0.10). Check your APIMart dashboard: prices can change.

Made by LOWLIGHT STUDIO. MIT licence.
