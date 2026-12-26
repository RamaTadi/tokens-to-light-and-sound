# Project notes

Public repo: keep personal details, work material and private links out. Commit code and text only, never video, audio or voice models.

## Goal and style
- Bottom-up explanations so a newcomer is never confused by science headlines. English narration with captions.
- One folder per topic. Voice: Kokoro `af_heart`, speed 0.95. 1080p30.
- Weave true stories into the narration. Do not recreate real company logos; write names as text.
- DNA helix must be right-handed.

## Status (genetics)
- Episode 1 re-rendered with review fixes (9 min 35 s), delivered for a final check.
- Episodes 2-5: script and scenes written, stills checked; not rendered.
- Episodes 6-7: planned in `genetics/plan/scenes.md`; narration and scenes not written yet.
- Later: merge all episodes into one film with chapter title cards.

## Look rules (from review)
- People and hands are smooth meshes (`common/shapes.py`), not stacked balls and rods. People are backlit, faceless figures.
- Write DNA as `DNA` for the voice; do not spell it out. No "simplified" corner labels.

## Verify before release
Cell count, DNA length and genome size, transposon share, Dutch Hunger Winter, muscle and dense-bone cases,
Casgevy trial details, Andrews conviction date, Jeffreys/Pitchfork sequence, Mendel, McClintock, Gelsinger.

## Rendering
The workflow narrates once, renders chunks on 20 parallel jobs, then joins them.
To check a change cheaply, in the episode folder: `python ../../common/narrate.py draft` (estimated timings, no voice model),
compile `common/rend.cpp` to `./rend` (command in the workflow), then `python episode.py check` (colliding or clipped text)
and `python episode.py stills <scene>` (one still per sentence, in `st/`). Episode 1 needs `PYTHONPATH=../../common` and has no `check`.
Episodes 2 onwards share `common/kit.py`; `c('words')` finds a sentence's start time, so keep those words in step with `script.txt`.

## Delivery
The video is a one-day workflow artifact named `video`; fetch it with `gh run download <run-id> -n video` (needs `*.blob.core.windows.net` allowed in network settings). Claude sessions may not create or delete releases, directly or through a workflow.

## Working agreements
- Write episodes 2-7 (narration and scenes) and check still frames; hold full renders until episode 1 is reviewed.
- Each episode ends on a question the next one answers, plus a "headline decoder" card. Book analogy throughout.
- Generic silhouettes for people, no victim names or crime detail, Franklin's photo drawn as a labelled illustration.
- True-story facts and sources: `genetics/plan/stories.md`.
- To render: edit `render-request.txt` (episode folder, optional scene names, change line 3 to retrigger) and push.
