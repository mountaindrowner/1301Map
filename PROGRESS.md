# Progress: The Empty Chair

## Finished
- Step 1: computer checked. Cloud container: Ubuntu 24.04, 4 CPU cores, 15 GB memory, 61 GB free, no graphics card.
  Python 3.13.18, FFmpeg 6.1.1 and Git 2.43 are installed. Blender is missing.
- Step 2: engine downloaded to `town-story-engine/` (commit 709befb). Not committed here; clone it again in a new container.
- Step 3: safety check done. Verdict: safe. Nothing from the project has been run.
- Step 4: README, TUTORIAL, CHARACTERS and all four SKILL.md files read.

## Waiting on
- STOP (Step 3): OK to run the project.
- Network access for Blender, the Microsoft voices and ElevenLabs (blocked by the environment's settings).

## Notes
- Use `make_video.py demo --final` for a 1080x1920 test; plain `demo` makes 540x960.
- New characters need Roblox files that this Linux container does not have. A `lunchlady` character is included (chef hat).
- Still blank: youth night start time, first night back.

## Choices
- (none yet)
