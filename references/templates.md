# The 8-block skeleton and how to fill it

Fixed things first (who, where, light), movement after. A prompt of 80 to 250 words is right for an 8 second shot. Longer only for recreating an exact reference or crowded scenes. Filled examples of every pattern are in `library/templates.json` (`python3 scripts/muse.py template list`).

1. **SCENE.** Who, where, when, what happens, as an ordered chain of verbs. With a first-frame photo: "the set exactly as in the first frame". Too many actions in one shot and the model invents or drops some.
2. **LIGHTING AND COLOUR.** Real sources with a direction ("warm tungsten from the two wall sconces and the lit sign"), and the palette as things ("muted blue and wood brown"). Skip "cinematic", "8K", "masterpiece": they give a plastic look.
3. **CAMERA AND LENS.** The camera as a place and a person ("a studio camera at eye level, 2 metres away"). ONE move per shot with a clear verb (push in, orbit a quarter circle). Write `no cuts` for a single shot. Fast camera plus fast action loses detail.
4. **FILM TEXTURE.** Physical things: the grain of old negative, halation around lights, motion blur. Leave it out if the photo already has the look.
5. **ACTING.** What causes the feeling, how the person hides it, where it shows in the body (breath, hands, swallow, jaw), tied to a second or a line. Never the bare emotion word: that gives stock acting.
6. **IMAGE REFERENCES.** Only in reference mode: one job per image ("the host from @Image1 gives ONLY face, hair and body; clothes are described below; @Image2 gives ONLY the room"). In frame mode there are no @ tags: the photo is the first frame.
7. **TIMED SHOTS.** `Shot 1 [0-4s] ... Hard cut. Shot 2 [4-8s] ...`, each shot with its framing, action and line. 3 to 6 shots for 15 s.
8. **SOUND AND LOCKS.** Ambience with its source, each spoken line in quotes with the speaker named, `No music`, `No speech` where it applies, `No on-screen text`, and positive locks at the end ("same face, glasses and jacket for the whole shot").

## Rules that save takes
- Describe only what is seen and heard. A note like "add a title later" is rendered into the video.
- Say it positively: "in a blue suit", not "not in her scrubs". Naming what you do not want can make it appear.
- Keep your own words. Rewriting a prompt into something fancier usually makes it worse.
- One idea or a few beats per clip. A story with many beats is several clips of about 10 s.
- Judge a prompt over three takes, not one.

## Dialogue and voice
- Lines in quotes, speaker named, each line ONCE, at most about 3 words per second (10 s is about 30 words; 15 words in 8 s is the safe side).
- One line per shot when there are several shots. Two speakers with similar voices blur: use one speaker per clip.
- Through APIMart you cannot fix a voice (no reference audio). Describe it the same way every time ("warm, low, relaxed American voice"). Whether that keeps the voice steady across clips was not measured. If you need one exact voice for a whole piece, write `No speech.` and add the voice in your editor.
- The language of the prompt sets the language of the video.

## Length and cuts
Up to about 12 s: one shot. 13 to 29 s: one shot, then check the second half and fix it. 20 s or more may add a cut nobody asked for: say `one continuous shot, no cuts` or declare the cuts yourself.

## Modes: which one
- Text only: a place, a thing, an animation.
- `frame` (one photo as the first frame): the right choice when a person's face, outfit or a specific set must match your photo. In our tests it kept the face, glasses and outfit every time.
- `reference` (1 to 10 images used as references): good for places, objects, outfits and product sheets. In our tests it did NOT keep a person's face from a single photo (0 of 5 clips); with a long written description and two images it held once but rebuilt the set and blanked a sign's lettering. Use frame mode for the person.
- Start from the original photo each time you redo a shot, never from a previous AI result: every pass deforms faces, hands and objects a bit more.
