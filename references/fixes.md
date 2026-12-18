# Bad take: symptom, cause, ONE change

Labels: [official] Meta's guide, [tested] we ran it, [third party] someone else did. Test the fix on ONE take before you spend on a batch. Two failures of the same kind: change the approach (another mode, another engine), do not insist.

| Symptom | Likely cause | One change |
|---|---|---|
| The person is not the person in your photo | Reference mode with the photo as a reference lost the face in 5 of 5 clips [tested] | Send the photo as the FIRST FRAME (`--mode frame`). If you must use reference mode: "the host from @Image1" plus face, hair, outfit and glasses described, and two or more photos |
| The face drifts in shots that change framing a lot | Only the first frame comes from your photo | Make shot 1 a faithful front view; name the same outfit and glasses in every later shot; cut the clip at the wide shot and anchor again with another photo as first frame |
| A sign or lettering in the set comes out blank or crooked | Reference mode rebuilds the set; spelling is not guaranteed [official, tested] | Use frame mode; write `The sign reads exactly "ON AIR"`; or add the text in your editor |
| The set changes when the camera moves | The model invents what it has not seen [tested] | Move less (a push-in or a short orbit), name what is behind, or give a photo of the empty set as a reference |
| A small accessory twists or vanishes | Fine details and accessories are a known weakness [official] | Name it in every shot, with its description; use shots where it faces the lens; start from a good photo in frame mode |
| People talk when nobody asked | Characters may speak on their own [official] | Add `No speech.` |
| There is music although you wrote "no music" | It is sometimes ignored [official] | Remove words like "trailer" or "score"; if silence matters, replace the audio in your editor |
| The line comes out changed | A long line, two speakers, or the line written twice in the prompt | One line per shot, under 3 words per second, each line once, "says exactly this and nothing else" |
| The wrong person says the line | Lines not tied to a speaker [third party] | Name and line in the same sentence ("The host says ...") and one shot per speaker |
| The voice differs between clips | No reference audio at APIMart [official] | Describe the voice the same way every time, or add the voice in your editor over `No speech.` |
| Shots are skipped or reordered | A long list in a clip over 13 s [official, third party] | Split into clips of about 10 s; fewer than 16 shots per clip; a time range on every shot |
| The cut lands a frame early | A trait of the model [third party] | If it has to hit a beat, generate the shot and cut it in your editor |
| A cut nobody asked for in a long shot | Clips of 20 s or more can add one [official] | `One continuous shot, no cuts.` and shorten |
| Body or hands go wrong in fast action | A known weak point [official, third party]. (Our 6 s fast clip of someone tossing oranges had no corrupted hands, so it varies) | Describe contact and body position, a camera that follows, shorter shots |
| A dark scene gets lit | The model adds fill light [official] | Start from a dark key frame made with an image model, as the first frame |
| `content_policy_violation` | The content filter, which varies [official; 1 of 5 clips in our session] | Rewrite without famous names, brands, violence or revealing clothing, and try once. Do not loop |
| It looks plastic | "cinematic", "8K", "50mm", "film grain" as empty labels [third party] | Real light sources and materials instead |
| Flat, stock acting | The emotion was named and nothing else [third party] | Cause of the feeling, how it is hidden, where it shows (breath, hands, jaw), tied to a second |
| Phones or screens appear that you did not ask for | "smartphone video" is read literally [third party] | Do not name the recording device; describe the framing |
