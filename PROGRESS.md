# Progress: The Empty Chair

## "Nope: The Story of Jonah" (current project)

Instructions: `reference/nope-instructions.md` (kept out of git). Everything for this video is in `nope/`. Nothing about it needs approval between steps.

**Where it stands**
- [x] 1. Voices, music, sounds: `nope/audio/final_audio.wav`, 3:13.8, first "Nope" at 9.2 s. Every line checked with speech-to-text.
- [x] 2a. Characters and costumes built
- [x] 2b. Costume pictures and four test clips in `nope/checks/`. Fixes from them: Jonah now lifts his hem to run and leaves his sandals, the Worm rides the boat tip, faces stay uncovered
- [x] 3a. All 83 shots written (`scene1.py` to `scene7.py`)
- [x] 3b. `nope/out/nope-storyboard.mp4` (sent)
- [x] 4. Final pictures, one scene at a time (`nope/out/final/`), then `nope/out/nope-final.mp4`
- [x] 5. Final checklist passed. `nope/out/nope-final.mp4`: 3:13.8, 1080x1920, 232 MB, sent to the user. Nothing is owed unless they ask for changes.

**How to carry on after a break:** `audio/`, `raw/` and `out/` are not in git. If they are gone, run `fetch.py` (recordings are in the ElevenLabs flow named in that file), `build_audio.py`, `mouths.py`, `makefolk.py`, `cuts.py`, then `render.py`, which skips pictures that already exist.

**Choices made where the file left room**
- Narrator: the same ElevenLabs voice as the earlier videos, 1.30x with the pitch rising. Everybody else plays at normal speed. ElevenLabs Creator plan, so no credit line is needed.
- To fit 3:15, the silences were tightened. No shot was cut.
- Robes are real 3D cloth shapes for this video (`people.py`), with sleeves, belts, hems and a cloak that follows late.
- The Worm has no arms. His "muscles" only pop up when he flexes.
- ElevenLabs' own transcribe only repeats the script, so it isn't a real check. faster-whisper (in `/opt/stt`) does that job.
- Quiet shots 41, 42 and 64 to 66: the Worm is not hidden in them, and there are no effects.
- Simplified: Jonah's travel sack was not built, the King's change into sackcloth is done with a cut, and the cow has no tear.

---

### Version 2 (asked for after version 1 was sent)
- **A real ending.** Worm: "So when God says go... what are you gonna say?" Everyone: "On it!" Jonah: "Okay. On it." Short hold, music fades. The old loop that cut off on "go" is gone because it felt unfinished.
- **Fish under water** after shot 37 (shots 71a, 71b, 72, 73).
- **The long walk** after shot 46 (shots 74a to 78). The Bible doesn't say how long it took to *reach* Nineveh, so no number is given for that. It does say three days to walk *through* it (Jonah 3:3), so that is what the Worm says.
- Length is now 3:42, longer than the 3:15 in the first plan.
- Jonah's last line was first cut from the wrong part of the recording ("On it. On it."); the times are now measured by hand in `build_audio.py`.
- After changing timings: `build_audio.py`, `mouths.py`, `cuts.py`, then `shift.py <old cuts.json>` keeps the pictures that are still good.
- Status: DONE and sent. `nope/out/nope-final.mp4`: 3:42.0, 1080x1920, 269 MB, -14.3 LUFS, sound in sync, no black or frozen parts. Version 1 is kept as `nope-final-v1.mp4`. Nothing is owed unless they ask for changes.

## Finished
- Step 1: computer checked. Cloud container: Ubuntu 24.04, 4 CPU cores, 15 GB memory, 61 GB free, no graphics card.
  Python 3.13.18, FFmpeg 6.1.1 and Git 2.43 are installed.
- Step 2: engine downloaded to `town-story-engine/` (commit 709befb). Not committed here; clone it again in a new container.
- Step 3: safety check done. Verdict: safe.
- Step 4: README, TUTORIAL, CHARACTERS and all four SKILL.md files read.
- Step 5: installed in `/opt/tse`: Blender 5.3.0 (checksum verified) and a Python virtual environment (`/opt/tse/venv`). `setup_check.py` says ALL READY.
- Step 6 (part): Microsoft voices work. Samples made at +10% speed: Brian, Andrew, Eric, Ava.

- Step 6 (more): made ElevenLabs Adam samples through the connected ElevenLabs account (no key needed): voice `pNInz6obpgDQGcFmaJgB`,
  model `eleven_multilingual_v2`, then sped up 1.3x and 1.4x with the pitch rising too (ffmpeg `asetrate`).

- Step 7: test video finished (1080x1920, 10 s, sound OK by measurement). About 8.7 s a frame. Sent for review.
- Fix: the caption timer lost the last two words. Use ElevenLabs' own word times (divide by 1.4) instead of the project's aligner.
- To do: the caption and colour step takes about 1.1 s a frame; split it across processors for the long video.

- Step 8a: script approved exactly as written (140 words). Kevin = `jax` (blond, blue hoodie). Max = `ben` (brown hair, orange shirt).
- Script changes the user asked for (these replace the approved lines):
  - The lunch lady is now **the pastor** (a man): "The pastor guards it with a ladle. He doesn't miss."
  - "It was mine!" is a big excited moment, then: I said, "For how long?!" He said, "Since before you moved in, dude. Sit down. Your fries are getting cold."
  - The end stays excited: "So I sat down! And before I even took a bite, they pulled up another empty chair!"
- Step 8b: re-recorded (45.5 s with the end card). `empty-chair/build_voice.py <jon|paul|jamar> out` assembles it.
  Pastor voices: 1 = Jon `Cz0K1kOv9tD8l0b5Qu53`, 2 = Paul `yPPPvy89s6x00I9xDhZC`, 3 = Jamar `xdevVyQ8uiISD5fUWcJy`.
- Scene built: `main-street/` (reusable for later videos). To use it with a fresh engine copy: link `main_street.py` and
  `main_street.json` into `town-story-engine/bounce/render/setlib/`, then run `make_cast.py town-story-engine`.
  - `main_street.py`: the street, long table, string lights and the church (from the user's photos).
  - `street_props.py`: empty chair, MAX and YOU chairs, ladle, seated townspeople, the blue night look (`LATE`).
  - `stills.py`: test pictures. Pastor = `principal` + sunglasses; without glasses use `principal`.
  - The empty chair is at (0, 0) facing the camera, church behind it. Use `empty_chair` until the name is revealed.

- Step 8b approved ("That's perfect"). Pastor voice 1 = Jon.
- Step 8c built in `empty-chair/`:
  - `story.py`: all 12 story parts, 32 shots, timed to `timings.json`. `sheet.py`: contact sheet, one picture per shot.
  - `render.py preview|final [parts]` draws frames (skips finished parts), then `finish.py preview|final` adds color, captions,
    end card, music, sounds. Needs `out/vo_jon.wav` copied to `town-story-engine/bounce/clips/empty_chair/audio/vo.wav`.
  - `music.py`: original music that drops low at the sneaking, stops on "It was mine!", returns at "So I sat down!".
    To use another track, put it at `clips/empty_chair/audio/music.mp3`.
  - `end_card.py`: navy and gold end card (uses the local `logo.png`).
  - Costumes from `make_cast.py`: pastor, king, celebrity, and softer sad faces.

- Step 8c/8d preview sent; user answered "Full resolution" = go for the final render. No date given, so none on the end card (reminder done).
- Step 8e DONE: all 12 parts at true 1080x1920, finished and checked (45.5 s, 24 fps, -14.3 LUFS, peak -3.5 dB, every shot and cut looked at). Local copy: `empty-chair/out/the_empty_chair_FINAL.mp4` (not in git).

- Pastor redesign (user asked after seeing the final): side part + faded sides, mustache a bit lower, black t-shirt, jeans, Latino. Built by `main-street/pastor_look.py` (run by `make_cast.py`). DONE: his shots redrawn with `empty-chair/fix_shots.py`, video rebuilt, checked, and saved as `out/the_empty_chair_FINAL.mp4` (sound identical to the first version). Old version kept as `out/the_empty_chair_v1_suit_pastor.mp4`.
- Music swapped for the song in the user's own 10 s clip: `empty-chair/song_loop.py <clip>` makes the seamless loop (`audio/music.flac`, not in git: it is someone else's song), then `finish.py final sound` (redoes only the audio, about 2 min). Previous version kept as `out/the_empty_chair_v2_built_music.mp4`.

## Waiting on
- User to listen to the sound and check night, time and address on the end card before posting. Next video, in a new session: "It's Illegal to Sit Alone".

## Notes
- Use `make_video.py demo --final` for a 1080x1920 test; plain `demo` makes 540x960.
- New characters need Roblox files that this Linux container does not have. A `lunchlady` character is included (chef hat).
- Still blank: first night back after the holidays. Leave it off the end card; remind once before the final render.

- Fix: Microsoft voices failed on a certificate error. Appended `/root/.ccr/ca-bundle.crt` to the certifi file inside the venv.
- `settings.json` points `blender` at `cpu-render/blender` (our add-on), `render_jobs` 2. It draws with Cycles at 720x1280 and enlarges
  to 1080x1920: about 7 s a frame instead of 78 s, with no visible loss. The project's own files are unchanged.
- Run everything with `/opt/tse/venv/bin/python`.

## Choices
- OK given to run the engine and install its tools.
- **Narrator (every video): ElevenLabs Adam at 1.4x with the pitch raised.** Recipe is in Step 6 above.
- Church photos (kept locally in `reference/`) guide the building at the end of Main Street: cream stucco, gabled front,
  tall open arch with a cross on top, arched doorway and windows, red tile roofs, palms, round hedges, low entrance sign.
- `logo.png` made from the logo screenshot (blank background patched where the app's pencil button was). Local only.
- Interior photos (lobby, sanctuary) are kept locally only. Plan: use them for the second video, "It's Illegal to Sit Alone".
- Names Max and Kevin are approved.
- End card: Wednesday nights, 7 PM. Laredo Church of the Crossroads, 1301 International Blvd, Laredo, Texas.

# The First Spot (Children's Theater, widescreen, about 3:47)
- Instructions: `reference/first-spot-instructions.md` (local only). Names Milo and Ruby approved by the user.
- Audio first (user's request). `first-spot/build_audio.py` makes everything from `first-spot/raw/`; `check_audio.py` checks every word and level.
  One file per line in `lines/`. To use a real person's voice: put it in `first-spot/swap/line_NN.wav` and rebuild.
- Voices (ElevenLabs): Milo = Adam `pNInz6obpgDQGcFmaJgB` at 1.17x; Giant Milo = same voice at 0.74x; Ruby = Clover `xJRXl2nYduTd7GdX8s7Q`;
  Trophy = Coach Cap `SYXbTJsLE7zmSjr1DchT`; Controller = Retro Robot `ZEcx3Wdpj4EvM8PltzHY`; Sandwich = Mike Mills `HKbFFcBRGPUlbvaVfsCZ`.
- Added at the user's request: "HUSS HUSS HUSS" (hard-breathing chant from the trend) in Milo's voice: brushing teeth (after 17) and racing Grandma (after 18).
- Music: two ElevenLabs tracks (not in git). ElevenLabs flow `7U9vXW6XWvEP9cMtD6MF`, generations `6VA03yBdqokxeLZ2tzwt` (fun) and `u70R9qqlaU8NdC5vgfft` (warm).
- ElevenLabs "transcribe" on its own recordings only hands back the script. Use `check_audio.py` (pocketsphinx) instead.
- User approved going ahead: "Make the video now." All 28 scene parts (79 shots) are staged in `first-spot/story.py`, every shot and cut looked at.
- To finish (from `first-spot/`, with `/opt/tse/venv/bin/python`): `board.py` draws the storyboard stills, `finish.py storyboard` makes `out/first-spot-storyboard.mp4`;
  `render.py` draws all 5,177 pictures (about 4 hours, 4 parts at a time, picks up where it stopped), `finish.py final` makes `out/first-spot-final.mp4`.
  Helpers: `stills.py` (one picture per shot), `motion.py` (small motion sheets), `cuts.py` (pictures around every cut).
  The audio (`audio/`) is not in git: if the container was wiped, fetch the music again and run `build_audio.py` first.
- At the end: remind the user to test the file on the actual theater computer, with sound, a few days before teaching.
- Storyboard version delivered (first audio). FINAL delivered: `out/first-spot-final.mp4`, 1920x1080, 24 fps, 3:47, about 210 MB. Every shot looked at, sound in sync, no black pictures.
- Voice choppiness (user feedback): lines recut from silence to silence in `build_audio.py` (same timing). First audio kept in `audio/v1/`; to swap back, copy `audio/v1/final_audio.wav` over `audio/final_audio.wav` and run `finish.py final`.
- ffmpeg's AAC "tns" option added small clicks that are not in the finished audio. `finish.py` now turns it off (`-aac_tns 0 -aac_pns 0`, 320k). The storyboard file was made before this fix.
- Waiting on: the user judges the voices by ear.
- User asked for a version WITHOUT the "Put God First" ending screen, ending on Milo celebrating: `NOCARD=1 build_audio.py` (files in `audio/nocard/`; the song's last note lands at the end), then `finish.py nocard` -> `out/first-spot-nocard.mp4` (3:36). The version with the ending screen is kept.

# Even If (Shadrach, Meshach and Abednego, Children's Theater)
- Instructions: `reference/even-if-instructions.md` (local only). User's changes that REPLACE parts of that file:
  - **Portrait 1080x1920**, not widescreen.
  - **No real 3D robes and no cloth simulation.** Keep the normal characters and just change their costumes: painted clothes, plus simple hats and beards.
- Order: costume pictures (STOP for OK), animation test (STOP), voices (STOP), storyboard (STOP), full version.
- **Stage 2, costume pictures: made and sent, WAITING for the user's OK.** Do not start the animation test before that.
  - `even-if/cast.py` makes all 21 people (9 main, 12 crowd) into the engine; `even-if/look.py <page,...>` draws the pictures into `even-if/out/looks/` (use `RES=1920x864 SMP=6`). In a new container, link `even-if/sets/*` into `town-story-engine/bounce/render/setlib/` first.
  - Elbows and knees bend (`even-if/blender_side.py`, effect "bend"); the full bow is `BOW` in `look.py`. Bowing needs `TSE_PIT=-9`.
  - Museum carvings used: Stela of Nabonidus (British Museum); Metropolitan Museum 322611, 322613, 322615, 322620, 322623, 322625, 322612, 324595, 324596, 322586 (`https://www.metmuseum.org/art/collection/search/<number>`).
- **Costumes approved by the user** ("Cool build it"), as they were: no skirt piece added, no 3D robes.
- **Stage 3, animation test: APPROVED by the user** ("Looks great go for it"). **Stage 4, voices: all seven voices APPROVED, but PITCHED UP A LITTLE so they sound kiddish (user: "Sure just pitch them up a little to make sure they sound kiddish").** Making the full audio now. Then the full audio (3:15 to 3:50), then STOP to listen again. Clips were drawn at 720x1280 and enlarged to 1080x1920 (about 3.5 s a picture); tell the user, and settle the size of the final video with them.
  - `even-if/rig.py` moves people from where their feet are planted (no sliding); `faces.py` = own faces with blinking, looking and mouth shapes; `talk.py` = mouths from words; `clips.py` = the four clips (`clips.py check 1,2,3,4` tests every frame); `still.py 1:2.5` = one full-size picture; `render_clips.py draft|final`; `finish_clips.py` -> `even-if/out/clips/even-if-test-*.mp4`.
  - Sandals got rounded toes and heels so steps can roll. Soft flames = effect "flames" in `blender_side.py`, set `ei_fire`.
  - Trial voices only (ElevenLabs): Shadrach = Presley `lSgrIecVcmfFWcGUmO1H`, Abednego = Joshua `LxsCEphJBnRAyXU02gTG`. Fetch again with `even-if/fetch_clip_voices.py`.
- **Voice samples** (ElevenLabs flow `locO7aoJ2xe7IrYFKuQH`; `voice_samples.py` fetches and evens them out into `even-if/out/voices/`; `check_bow.py` tests that every "bow" rhymes with "cow"). Not final until the user says so:
  - Trumpet Kid = Adam `pNInz6obpgDQGcFmaJgB` (eleven_multilingual_v2, sped up 1.17x with the pitch); all others eleven_v4 at normal speed.
  - Shadrach = Presley `lSgrIecVcmfFWcGUmO1H`; Meshach = Luis `JMggHO1NiDgr3D9FFONs`; Abednego = Joshua `LxsCEphJBnRAyXU02gTG` (take "abednego-2");
    King = Charlie `V1ThYH2bR7pWHIpXpKPj`; Herald = Albert B. Squid `f1w4R5zdOEHtIZfIaVFa`; Official = Alan Ace `1riC9LCgsmhq4ZULTvAz`.
  - To force the right "bow" in eleven_v4, write it as `/baʊ/`; captions must still say "bow".

## Even If, Stage 4: full audio APPROVED ("Yes make the moves to make the video"). Stage 5 (sets) then storyboard in progress
- `even-if/out/even-if-audio.mp3`, 3:49.6 (limit 3:15 to 3:50), end card held 10.4 s. All 49 spoken lines match the script word for word.
- Rebuild (in `even-if/`): `python fetch.py` (recordings and music), `python build_audio.py` (about 30 s), `python check_audio.py`, `python check_bow.py kA_a kC_a kD_b s_herald ...`.
- Voices raised as asked ("pitch them up a little to make sure they sound kiddish"). Change the numbers in PITCH / SPEED at the top of `build_audio.py`.
- The Official's line 32 was recorded again (first takes were much too deep). "Then bow!" uses take kD_b (clearer).
- Shot timings and sound cues for the pictures: `even-if/audio/timings.json` (made by the builder).

## Even If, Stage 5 (sets) done, Stage 6 (storyboard) being made
- Set: `even-if/sets/ei_plain.py` (statue, king's platform, furnace, city) and `ei_fire.py` (inside the furnace); `sets_test.py` draws views. New container: link `even-if/sets/*` into `town-story-engine/bounce/render/setlib/`.
- `even-if/shots.py` = every shot, moving, timed to the audio (framework `stage.py`, props and the Fourth Man `ei_props.py`). `check_shots.py [ids]` tests every frame for feet and gaps.
- `board.py [ids|all] [1080x1920] [samples]` draws the stills into `out/board/` plus contact sheets; `finish.py storyboard` -> `out/even-if-storyboard.mp4`; later `finish.py final` -> `out/even-if-final.mp4` (needs `out/final/<shot>/frames`).
- **CHANGE from the user: this video is for SOCIAL MEDIA, not for teaching live.** The "Ask Pastor Mark" line and its shot (old 50) are gone from the sound, pictures and captions. The Kid asks his question, two quiet seconds, then the sneeze. Don't put it back.
- **Storyboard v2: `even-if/out/even-if-storyboard.mp4` (1080x1920, 3:45.8). WAITING for the OK and the drawing size** (enlarged about 7 to 8 h, true full size about 16 h). Known for the full version: recheck the stairs shot (s17) in motion.
- **No logo, no church name, no promotion anywhere in this video (user: "No logo or add, this be on another social media").** The end card is only "EVEN IF." and the verse. Don't put the logo back.
- **User: "Yeah, do it" (2026-12-29) = make the full moving version: 720x1280 enlarged, captions moved up (done, `base` in `finish.py`).** Draw with `render.py` (goes on where it stopped), join with `finish.py final`.

## Even If, Stage 7: full moving version DONE and sent (2026-12-29)
- `even-if/out/even-if-final.mp4`: 1080x1920, 24 fps, 5,419 pictures, 3:45.8, 186 MB. Not kept in git; the container is temporary, so the copy sent in chat is the one to save.
- Drawn at 720x1280 and enlarged (agreed). No Pastor Mark, no logo, no promotion. End card: EVEN IF. + Daniel 3:18 (GNT).
- Every shot looked at. Fixed along the way: king's red face when he blinks (`faces.py`), flames poking through the furnace wall (`sets/ei_fire.py`).
- Checked: sound exactly in step, no black pictures, nothing frozen except the end card, captions off faces.
- To change a shot: `cd even-if; python render.py <ids>` then `python finish.py final` (this needs all the drawn pictures in `out/final`; if they are gone, everything has to be drawn again, about 8 hours).
- APPROVED: the user saved the video and said it looks great. Nothing left to do.
