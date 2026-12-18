# Where this comes from

All about Muse Video 2 (launched 16 Dec 2026), read on 17 Dec 2026. Confidence: [official] Meta or APIMart, [reseller] a platform's own usage notes (interested party), [third party] a creator's test, [tested] our own clips.

## Official
- Meta's prompting guide: https://dev.meta.ai/docs/skills/muse-video-2-guide.md [official]. The best single source: reference tags, describe only what is seen and heard, positive phrasing, dialogue, timings, length, a problems table.
- Meta's API docs: https://dev.meta.ai/docs/muse-video [official]. What the model can do natively (more than APIMart exposes), and the safety rules.
- Meta's launch demos: https://research.meta.ai/blog/muse-video2-and-image2 [official]. Twelve example prompts.
- APIMart reference for `muse-video-2-ext`: https://docs.apimart.ai/en/api-reference/videos/muse-video-ext/generation.md [official]. The exact parameters used by `scripts/muse.py`.
- Higgsfield's guide: https://higgsfield.ai/guides/muse-video-2 [reseller]. Usage advice: subject and action first, no "cinematic" or "8K", emotion through physical action, timestamps accurate to about half a second, 3 to 6 shots for 15 s.

## Third parties
Creators who tested the model on 17 Dec 2026 (YouTube: Nate Herk, Brock Mesarich, Taha El Harti, Evan Burger, ModelProbe, Joseph Martin) and the GitHub list `mofa-si/awesome-muse-video-2-videos`. What we took from them, marked [third party] where it appears: longer prompts that explain why a character behaves a certain way give better acting; up to 17 shots per generation; describe a character once and paste the same words everywhere; about 3 words of dialogue per second; the model cut about a frame early against another model; it is weaker for cinema and stronger for social clips with your own photo. Treat these as hints, not guarantees.

## Our own tests
"We" in these notes means LOWLIGHT STUDIO, a studio that makes AI video and tested the model the day it launched (17 Dec 2026). All clips 9:16, one photo of the same person.
- Frame mode (photo as first frame), four clips of 8 s: a single talking shot, a two-shot clip with a hard cut, held-back acting in the 8-block form, and a camera orbit with no speech. Plus one fast-action clip of 6 s.
- Reference mode (photo sent as a reference), five clips: the face was lost in all five. One further try with a long written description of the person and two images kept the face once, but the set was rebuilt and a sign's lettering came out blank.
Findings: spoken lines came out word for word (6 of 6) with the mouth following them; the face and outfit held in frame mode; orbiting the camera made the model invent the unseen side of the set. Small samples: treat them as strong hints, not laws.

## Not used
Anything that talks about 2 to 10 second clips, 9 images or `muse-video-ext` is Muse Video 1. Muse Image guides are about stills.

## Still unknown
- Whether the voice stays steady across clips at APIMart: not measured.
- The exact per-second price on an invoice: $0.012 comes from the catalogue.
- Meta says naming film cameras and eras helps and also warns against "50mm" and "film grain" as decoration: untested on our own clips.
