#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 LOWLIGHT STUDIO
"""
muse.py: the engine of the Muse Video 2 prompts skill. Standard library only.

  python3 scripts/muse.py check prompt.txt --seconds 8 --mode frame --images 1   # lint a prompt before you spend
  python3 scripts/muse.py cost --seconds 8                                       # what a clip costs
  python3 scripts/muse.py template list                                          # the bundled, filled prompt templates
  python3 scripts/muse.py template show talk-to-camera                           # print one (add --out file.txt to save)
  python3 scripts/muse.py generate out.mp4 --seconds 8 --ratio 9:16 --prompt-file prompt.txt --mode frame --image photo.png
  python3 scripts/muse.py status TASK_ID --out out.mp4                           # pick up a clip that was still rendering
  python3 scripts/muse.py verify out.mp4                                         # contact sheet + audio, to check the take
  python3 scripts/muse.py example                                                # the whole flow, offline, nothing spent

Generation uses your own APIMart account: set APIMART_API_KEY in your shell (never in a file you share).
`generate` is a dry run until you add --yes, so nothing is spent by accident.
Price used: $0.012 per second at 720p (check your APIMart dashboard: prices can change).
"""
import argparse, base64, json, mimetypes, os, re, subprocess, sys, tempfile, time, urllib.error, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
LIBRARY = os.path.join(SKILL, "library")
API = "https://api.apimart.ai/v1"
MODEL = "muse-video-2-ext"
MILLS_PER_SECOND = 12          # 0.012 dollars per second, kept in thousandths of a dollar to avoid float rounding
RATIOS = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "21:9", "auto"]
LONG_DASHES = ("\u2014", "\u2013")


class UserError(Exception):
    pass


def cost_cents(seconds):
    """Rounded UP to the next cent."""
    return -(-seconds * MILLS_PER_SECOND // 10)


def money(cents):
    return "$%d.%02d" % (cents // 100, cents % 100)


# ---------------------------------------------------------------- check
def lint(text, seconds, mode, images):
    """Returns (serious, warnings). Serious ones would waste the clip or be rejected."""
    low = text.lower()
    serious, warn = [], []
    if not 4 <= seconds <= 30:
        serious.append("duration must be 4 to 30 seconds")
    if mode == "frame" and images != 1:
        serious.append("mode frame needs EXACTLY 1 image (it becomes the first frame)")
    if mode == "reference" and not 1 <= images <= 10:
        serious.append("mode reference takes 1 to 10 images")
    if mode == "text" and images:
        serious.append("text mode takes no images")
    if not text.strip():
        serious.append("the prompt is empty")
    if len(text) > 32000:
        serious.append("prompt is longer than 32,000 characters")
    if any(d in text for d in LONG_DASHES):
        warn.append("long dash in the prompt: use a comma, a colon or a full stop (it can end up read aloud or rendered)")
    # timed shots must fit the clip and run forward
    spans = [(float(a), float(b)) for a, b in re.findall(r"\[\s*(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\s*s\s*\]", text)]
    prev_end = 0.0
    for a, b in spans:
        if b <= a:
            serious.append("a timed shot ends before it starts: [%g-%gs]" % (a, b))
        if b > seconds + 0.01:
            serious.append("a timed shot runs to %gs but the clip is %ds" % (b, seconds))
        if a + 0.01 < prev_end:
            warn.append("timed shots overlap or go backwards near [%g-%gs]" % (a, b))
        prev_end = max(prev_end, b)
    if len(spans) > 16:
        warn.append("%d timed shots: more than about 16 per clip and the model starts skipping some" % len(spans))
    if seconds > 13 and len(spans) > 6:
        warn.append("clips over 13 s with a dense shot list skip shots: split into clips of about 10 s")
    # sound and text
    if "no music" not in low:
        warn.append("no 'No music' line: the model may add music (and the word 'trailer' always does)")
    quoted = re.findall(r'["\u201c]([^"\u201d]+)["\u201d]', text)
    if "no speech" not in low and not quoted:
        warn.append("no dialogue and no 'No speech': people in the shot may start talking on their own")
    if "no on-screen text" not in low and "no text" not in low and "reads exactly" not in low:
        warn.append("no 'No on-screen text' line: stray lettering may appear")
    for line in quoted:
        n = len(line.split())
        if n > 3 * seconds:
            warn.append("a line of %d words in %d s: too fast, keep to about 3 words per second" % (n, seconds))
    if seconds > 12 and quoted:
        warn.append("dialogue in a clip over 12 s: check the second half carefully")
    if len(quoted) > 1 and "exactly once" not in low and "once" not in low:
        warn.append("several lines: say each line is spoken once, and name who speaks it")
    if seconds >= 20 and "no cuts" not in low and "hard cut" not in low:
        warn.append("20 s or more can add a cut nobody asked for: write 'one continuous shot, no cuts' or declare the cuts")
    # words that hurt
    for w in ("cinematic", "8k", "masterpiece", "film grain", "50mm", "4k", "ultra realistic"):
        if w in low:
            warn.append("'%s' is an empty quality label and tends to give a plastic look: describe real light and materials" % w)
    if re.search(r"\b(smartphone|phone|phone-style)\b", low):
        warn.append("naming a phone or smartphone makes the model draw phones and screens in the scene: describe the framing, not the recording device")
    if re.search(r"\btrailer\b", low):
        warn.append("'trailer' brings music")
    if re.search(r"\b(add a title|in post|later add|we will add|to be added|edit later|cut here)\b", low):
        warn.append("production notes get rendered into the video: describe only what is seen and heard")
    if re.search(r"\b(do not|don't|without|avoid)\b", low):
        warn.append("negative phrasing found: naming what you do not want can make it appear (say what you want instead).")
    if "preserve 100%" in low:
        warn.append("'preserve 100%' tends to return the clip unchanged")
    if mode == "reference" and "@image" not in low:
        warn.append("reference mode without @Image1 tags: say what each image is for (face, place, outfit)")
    if mode == "frame" and "@image" in low:
        warn.append("frame mode has no @ tags: the photo IS the first frame; describe it as 'exactly as in the first frame'")
    return serious, warn


def cmd_check(a):
    text = open(a.file, encoding="utf-8").read() if a.file != "-" else sys.stdin.read()
    mode = a.mode
    serious, warn = lint(text, a.seconds, mode, a.images)
    print("words: %d | %d s | mode %s | cost %s (%s per second at 720p)" % (
        len(text.split()), a.seconds, mode, money(cost_cents(a.seconds)), "$0.012"))
    for s in serious:
        print("SERIOUS:", s)
    for w in warn:
        print("WARNING:", w)
    print("OK" if not serious else "FIX FIRST")
    return 1 if serious else 0


# ---------------------------------------------------------------- cost
def cmd_cost(a):
    if not 4 <= a.seconds <= 30:
        raise UserError("Muse Video 2 makes clips of 4 to 30 seconds.")
    total = cost_cents(a.seconds) * a.clips
    print("%d clip(s) of %d s at 720p: %s ($0.012 per second, rounded up to the cent)" % (a.clips, a.seconds, money(total)))
    return 0


# ---------------------------------------------------------------- templates
def load_templates():
    path = os.path.join(LIBRARY, "templates.json")
    try:
        return json.load(open(path, encoding="utf-8"))["templates"]
    except (OSError, ValueError, KeyError):
        raise UserError("The template library is missing or damaged: " + path)


def cmd_template(a):
    items = load_templates()
    if a.action == "list":
        for t in items:
            print("%-18s %-9s %2d s  %-5s %s" % (t["id"], t["mode"], t["seconds"], t["ratio"], t["title"]))
            print("%-18s %s" % ("", t["status"]))
        return 0
    found = [t for t in items if t["id"] == a.id]
    if not found:
        raise UserError("No template called '%s'. Run: python3 scripts/muse.py template list" % a.id)
    t = found[0]
    header = "# %s | mode %s | %d s | %s | %s images | %s\n# %s\n" % (
        t["title"], t["mode"], t["seconds"], t["ratio"], t["images"], t["status"], t["fill"])
    if a.out:
        open(a.out, "w", encoding="utf-8").write(t["prompt"] + "\n")
        print("wrote %s (settings: mode %s, %d s, %s, %d image(s))" % (a.out, t["mode"], t["seconds"], t["ratio"], t["images"]))
    else:
        print(header + t["prompt"])
    return 0


# ---------------------------------------------------------------- generate / status
def http(method, url, key, body=None, extra=None):
    h = {"Authorization": "Bearer " + key, "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    h.update(extra or {})
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        return json.load(urllib.request.urlopen(req, timeout=90))
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode()[:300]
        except Exception:
            pass
        raise UserError("APIMart answered %s. %s" % (e.code, detail or "Check your key and balance."))
    except (urllib.error.URLError, TimeoutError) as e:
        raise UserError("Could not reach APIMart (%s). The clip may still be rendering: do not resend, use `status` with the task id." % e)


def build_body(prompt, seconds, ratio, mode, image_paths):
    body = {"model": MODEL, "prompt": prompt, "duration": seconds, "resolution": "720p", "aspect_ratio": ratio}
    if image_paths:
        urls, total = [], 0
        for p in image_paths:
            if not os.path.isfile(p):
                raise UserError("Image not found: " + p)
            raw = open(p, "rb").read()
            total += len(raw)
            mt = mimetypes.guess_type(p)[0] or "image/png"
            if mt not in ("image/png", "image/jpeg", "image/webp"):
                raise UserError("Images must be PNG, JPEG or WebP: " + p)
            urls.append("data:%s;base64,%s" % (mt, base64.b64encode(raw).decode()))
        if total > 11 * 1024 * 1024:
            raise UserError("The images add up to more than 11 MiB. Shrink them (JPEG at about 2000 px is plenty).")
        body["image_urls"] = urls
        body["generation_type"] = "frame" if mode == "frame" else "reference"
    return body


def fetch_result(task_id, key, out):
    for _ in range(180):                        # up to about 24 minutes at 8 s
        s = http("GET", "%s/tasks/%s?language=en" % (API, task_id), key)["data"]
        state = s.get("status")
        if state == "completed":
            url = s["result"]["videos"][0]["url"][0]
            urllib.request.urlretrieve(url, out)
            return out
        if state == "failed":
            err = (s.get("error") or {})
            msg = err.get("message") if isinstance(err, dict) else str(err)
            raise UserError("The clip failed: %s. If it says content policy, rewrite the prompt without famous names, brands or violence and try once more." % (msg or "no reason given"))
        time.sleep(8)
    raise UserError("Still rendering after 24 minutes. Pick it up later: python3 scripts/muse.py status %s --out %s" % (task_id, out))


def need_key():
    key = os.environ.get("APIMART_API_KEY", "").strip()
    if not key:
        raise UserError("Set your APIMart key first:  export APIMART_API_KEY=...   (get one in your APIMart account; it is never stored by this skill)")
    return key


def cmd_generate(a):
    prompt = a.prompt if a.prompt else open(a.prompt_file, encoding="utf-8").read().strip() if a.prompt_file else ""
    if not prompt:
        raise UserError("Give the prompt with --prompt-file file.txt or --prompt \"...\"")
    images = a.image or []
    mode = a.mode or ("text" if not images else "")
    if images and not mode:
        raise UserError("Say how the image is used: --mode frame (it becomes the first frame, keeps a face) or --mode reference.")
    serious, warn = lint(prompt, a.seconds, mode, len(images))
    if a.ratio not in RATIOS:
        serious.append("ratio must be one of " + ", ".join(RATIOS))
    for s in serious:
        print("SERIOUS:", s)
    for w in warn:
        print("WARNING:", w)
    if serious:
        print("Fix the serious points first. Nothing was sent.")
        return 1
    body = build_body(prompt, a.seconds, a.ratio, mode, images)
    shown = dict(body)
    if "image_urls" in shown:
        shown["image_urls"] = ["<%d image(s), base64>" % len(body["image_urls"])]
    print("Settings:", json.dumps({k: v for k, v in shown.items() if k != "prompt"}, ensure_ascii=False))
    print("Prompt that will be sent:\n" + prompt + "\n")
    print("Cost: %s (%d s at 720p)" % (money(cost_cents(a.seconds)), a.seconds))
    if not a.yes:
        print("Dry run: nothing was sent and nothing was spent. Add --yes to generate.")
        return 0
    key = need_key()
    r = http("POST", API + "/videos/generations", key, body, {"Idempotency-Key": str(uuid.uuid4())})
    try:
        task = r["data"][0]["task_id"]
    except (KeyError, IndexError, TypeError):
        raise UserError("APIMart answered, but without a task id: " + json.dumps(r)[:300])
    print("task", task, "(rendering, usually 30 to 90 seconds)", flush=True)
    fetch_result(task, key, a.out)
    print("done: %s | spent about %s" % (a.out, money(cost_cents(a.seconds))))
    print("Next: python3 scripts/muse.py verify %s" % a.out)
    return 0


def cmd_status(a):
    key = need_key()
    fetch_result(a.task_id, key, a.out)
    print("done:", a.out)
    return 0


# ---------------------------------------------------------------- verify
def cmd_verify(a):
    if not os.path.isfile(a.clip):
        raise UserError("File not found: " + a.clip)
    if subprocess.run(["which", "ffmpeg"], capture_output=True).returncode != 0:
        raise UserError("ffmpeg is needed to check a take (macOS: brew install ffmpeg).")
    out = a.out or os.path.splitext(a.clip)[0] + "-check"
    os.makedirs(out, exist_ok=True)
    sheet = os.path.join(out, "frames.png")
    audio = os.path.join(out, "audio.wav")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.clip, "-vf", "fps=1,scale=240:-1,tile=8x1", "-frames:v", "1", sheet],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.getsize(sheet):
        raise UserError("Could not read frames from the clip: " + r.stderr[-200:])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.clip, "-vn", "-ac", "1", "-ar", "16000", audio], capture_output=True)
    print("contact sheet (one frame per second):", sheet)
    print("audio for transcription:", audio if os.path.isfile(audio) else "(the clip has no audio track)")
    print("Now look at the sheet: is it the same face, outfit and room in every frame? Then transcribe the audio")
    print("(any speech-to-text works, for example `pip install openai-whisper` then `whisper %s --model small --language en`)" % audio)
    print("and compare the words with your script.")
    return 0


# ---------------------------------------------------------------- example
def cmd_example(a):
    items = {t["id"]: t for t in load_templates()}
    t = items["talk-to-camera"]
    out = a.out or tempfile.mkdtemp(prefix="muse-example-")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "prompt.txt")
    open(path, "w", encoding="utf-8").write(t["prompt"] + "\n")
    print("1. Template written:", path)
    print("2. Lint it:")
    rc = cmd_check(argparse.Namespace(file=path, seconds=t["seconds"], mode=t["mode"], images=t["images"]))
    print("3. Cost:")
    cmd_cost(argparse.Namespace(seconds=t["seconds"], clips=1))
    print("4. Dry run of the request (no key needed, nothing sent):")
    photo = os.path.join(out, "first-frame.png")
    open(photo, "wb").write(base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="))
    cmd_generate(argparse.Namespace(out=os.path.join(out, "clip.mp4"), seconds=t["seconds"], ratio=t["ratio"], prompt=None,
                                    prompt_file=path, mode=t["mode"], image=[photo], yes=False))
    return rc


def main(argv=None):
    p = argparse.ArgumentParser(prog="muse.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="lint a prompt before you spend anything")
    c.add_argument("file", help="prompt file, or - for stdin")
    c.add_argument("--seconds", type=int, required=True)
    c.add_argument("--mode", choices=["text", "frame", "reference"], default="text", help="how the images are used (default text = none)")
    c.add_argument("--images", type=int, default=0, help="how many images you will attach")
    c.set_defaults(fn=cmd_check)

    k = sub.add_parser("cost", help="what a clip costs")
    k.add_argument("--seconds", type=int, required=True)
    k.add_argument("--clips", type=int, default=1)
    k.set_defaults(fn=cmd_cost)

    t = sub.add_parser("template", help="the bundled prompt templates (list, show)")
    t.add_argument("action", choices=["list", "show"])
    t.add_argument("id", nargs="?")
    t.add_argument("--out", help="save the prompt to this file")
    t.set_defaults(fn=cmd_template)

    g = sub.add_parser("generate", help="make a clip on your APIMart account (dry run unless --yes)")
    g.add_argument("out", help="where to save the mp4")
    g.add_argument("--seconds", type=int, required=True)
    g.add_argument("--ratio", default="9:16")
    g.add_argument("--prompt-file")
    g.add_argument("--prompt")
    g.add_argument("--mode", choices=["text", "frame", "reference"])
    g.add_argument("--image", action="append", help="repeat for several images")
    g.add_argument("--yes", action="store_true", help="really send it and spend the money")
    g.set_defaults(fn=cmd_generate)

    s = sub.add_parser("status", help="pick up a clip by task id")
    s.add_argument("task_id")
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_status)

    v = sub.add_parser("verify", help="contact sheet and audio of a finished clip, to check it")
    v.add_argument("clip")
    v.add_argument("--out", help="folder for the check files")
    v.set_defaults(fn=cmd_verify)

    e = sub.add_parser("example", help="the whole flow on a bundled template, offline")
    e.add_argument("--out", help="folder to write into (default: a temporary one)")
    e.set_defaults(fn=cmd_example)

    a = p.parse_args(argv)
    try:
        if a.command == "template" and a.action == "show" and not a.id:
            raise UserError("Which one? python3 scripts/muse.py template show <id>   (see: template list)")
        return a.fn(a)
    except UserError as ex:
        print(ex, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
