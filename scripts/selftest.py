#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 LOWLIGHT STUDIO
"""
selftest.py: offline test of every command of muse.py. No network, no key, nothing spent.

    python3 scripts/selftest.py

It checks the RESULTS (the numbers, the verdicts, the request that would be sent), not only that the commands run.
Exit 0 = the skill works on this machine.
"""
import json, os, shutil, subprocess, sys, tempfile

if "--help" in sys.argv or "-h" in sys.argv:
    print(__doc__)
    sys.exit(0)

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "muse.py")
LIB = os.path.join(os.path.dirname(HERE), "library", "templates.json")
TMP = tempfile.mkdtemp(prefix="muse-selftest-")
checks = []


def check(name, cond, detail=""):
    checks.append(bool(cond))
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond or not detail else ": " + str(detail)[-300:]))


def run(*args, env=None):
    e = dict(os.environ)
    e.pop("APIMART_API_KEY", None)
    e.update(env or {})
    r = subprocess.run([sys.executable, ENGINE, *args], capture_output=True, text=True, timeout=120, env=e)
    return r.returncode, r.stdout + r.stderr


def write(name, text):
    p = os.path.join(TMP, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


try:
    code, out = run("--help")
    check("the engine answers --help and names its commands", code == 0 and all(c in out for c in ("check", "cost", "template", "generate", "verify")), out)

    # cost: exact, rounded up to the cent
    for secs, want in ((4, "$0.05"), (8, "$0.10"), (15, "$0.18"), (30, "$0.36")):
        code, out = run("cost", "--seconds", str(secs))
        check("cost of %d s is %s" % (secs, want), code == 0 and want in out, out)
    code, out = run("cost", "--seconds", "3")
    check("cost refuses a clip shorter than 4 s in plain words", code == 2 and "4 to 30" in out and "Traceback" not in out, out)

    # check: good prompt passes, bad ones are caught
    good = write("good.txt", 'The host sits at a desk exactly as in the first frame. One continuous shot, no cuts. The host says in a warm voice, "Hello there, this is a test." Sound: room tone. No music, no on-screen text.')
    code, out = run("check", good, "--seconds", "8", "--mode", "frame", "--images", "1")
    check("a clean prompt is OK with no warnings", code == 0 and "OK" in out and "WARNING" not in out, out)
    code, out = run("check", good, "--seconds", "8", "--mode", "frame", "--images", "2")
    check("frame mode with 2 images is SERIOUS", code == 1 and "EXACTLY 1 image" in out, out)
    code, out = run("check", good, "--seconds", "40", "--mode", "frame", "--images", "1")
    check("a 40 s clip is SERIOUS", code == 1 and "4 to 30" in out, out)
    bad = write("bad.txt", 'A cinematic 8K masterpiece trailer. A woman says "' + " ".join(["word"] * 60) + '". Add a title later.')
    code, out = run("check", bad, "--seconds", "8", "--mode", "text")
    check("empty quality words, trailer, production notes and a too-fast line are all flagged",
          all(k in out for k in ("cinematic", "trailer", "production notes", "60 words", "No music")), out)
    timed = write("timed.txt", "Shot 1 [0-4s]: a. Hard cut. Shot 2 [4-12s]: b. No music, no speech, no on-screen text.")
    code, out = run("check", timed, "--seconds", "8", "--mode", "text")
    check("a timed shot that runs past the clip is SERIOUS", code == 1 and "runs to 12s" in out, out)
    dash = write("dash.txt", "A man walks " + chr(0x2014) + " slowly. No music, no speech, no on-screen text.")
    code, out = run("check", dash, "--seconds", "8", "--mode", "text")
    check("a long dash is flagged", "long dash" in out, out)
    ph = write("phone.txt", "A handheld smartphone video of a street. No music, no speech, no on-screen text.")
    code, out = run("check", ph, "--seconds", "8", "--mode", "text")
    check("naming a phone is flagged", "phone" in out and "WARNING" in out, out)

    # library: every template exists, is valid and passes its own lint
    lib = json.load(open(LIB, encoding="utf-8"))["templates"]
    check("the library has at least 10 templates with distinct ids", len(lib) >= 10 and len({t["id"] for t in lib}) == len(lib), len(lib))
    bad_ones = []
    for t in lib:
        f = write("t-%s.txt" % t["id"], t["prompt"])
        code, out = run("check", f, "--seconds", str(t["seconds"]), "--mode", t["mode"], "--images", str(t["images"]))
        if code != 0:
            bad_ones.append(t["id"])
    check("every template passes the linter with no SERIOUS point", not bad_ones, bad_ones)
    code, out = run("template", "show", "talk-to-camera")
    check("template show prints the prompt and its settings", code == 0 and "mode frame" in out and "exactly as in the first frame" in out, out)
    code, out = run("template", "show", "nope")
    check("an unknown template gives a plain error", code == 2 and "template list" in out and "Traceback" not in out, out)
    saved = os.path.join(TMP, "saved.txt")
    run("template", "show", "two-shot-cut", "--out", saved)
    check("template show --out saves a non-empty prompt file", os.path.isfile(saved) and "Hard cut" in open(saved).read())

    # generate: dry run builds the right request and sends nothing
    png = os.path.join(TMP, "frame.png")
    import base64
    open(png, "wb").write(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="))
    code, out = run("generate", os.path.join(TMP, "o.mp4"), "--seconds", "8", "--ratio", "9:16", "--prompt-file", good, "--mode", "frame", "--image", png)
    check("generate is a dry run without --yes and needs no key",
          code == 0 and "Dry run" in out and '"model": "muse-video-2-ext"' in out and '"generation_type": "frame"' in out and "$0.10" in out and "Prompt that will be sent" in out and "exactly as in the first frame" in out and not os.path.exists(os.path.join(TMP, "o.mp4")), out)
    code, out = run("generate", os.path.join(TMP, "o.mp4"), "--seconds", "8", "--prompt-file", good, "--image", png)
    check("an image without --mode is refused with an explanation", code == 2 and "--mode frame" in out and "Traceback" not in out, out)
    code, out = run("generate", os.path.join(TMP, "o.mp4"), "--seconds", "8", "--prompt-file", good, "--mode", "frame", "--image", png, "--yes")
    check("--yes without a key stops with a plain message and sends nothing", code == 2 and "APIMART_API_KEY" in out and "Traceback" not in out, out)
    code, out = run("generate", os.path.join(TMP, "o.mp4"), "--seconds", "8", "--ratio", "7:3", "--prompt-file", good, "--mode", "text")
    check("a ratio the model does not offer is refused", code == 1 and "ratio must be" in out, out)

    # verify: only when ffmpeg exists
    if shutil.which("ffmpeg"):
        clip = os.path.join(TMP, "clip.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=duration=3:size=160x90:rate=24",
                        "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-shortest", "-pix_fmt", "yuv420p", clip], capture_output=True)
        code, out = run("verify", clip)
        sheet = os.path.join(TMP, "clip-check", "frames.png")
        check("verify makes a contact sheet and an audio file", code == 0 and os.path.getsize(sheet) > 0 and os.path.getsize(os.path.join(TMP, "clip-check", "audio.wav")) > 0, out)
    else:
        print("  skip verify (ffmpeg is not installed: it is optional)")

    code, out = run("example", "--out", os.path.join(TMP, "example"))
    check("example runs the whole flow offline and writes the prompt", code == 0 and "Dry run" in out and os.path.getsize(os.path.join(TMP, "example", "prompt.txt")) > 100, out)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("%d/%d checks passed" % (sum(checks), len(checks)))
sys.exit(0 if all(checks) else 1)
