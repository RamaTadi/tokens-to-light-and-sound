# Project notes

Public repo: keep personal details, work material and private links out. Commit code and text only, never video, audio or voice models.

## Goal and style
- Bottom-up explanations so a newcomer is never confused by science headlines. English narration with captions.
- One folder per topic. Voice: Kokoro `af_heart`, speed 0.95. 1080p30.
- Weave true stories into the narration. Do not recreate real company logos; write names as text.
- DNA helix must be right-handed.

## Status (genetics)
- All seven episodes are rendered and delivered for review (1080p, plus a 720p phone copy of about 19 MB each).
- After that review everything was redrawn in code. From four competing styles the owner chose **Keeper's Miniature**: a handmade world of felt, yarn, clay and painted wood (2026-12-27).
- In the new style so far: the light and the quilted felt backdrop in all seven episodes; the main scenes of Episode 1 (thread, cell, proteins, nucleus, library, laboratory, spools); the baby's room in Episode 7. Still to redraw as full places: the other scenes of Episodes 2 to 7, where people often have no floor yet. Episode 1 has been re-rendered in the new style; the delivered videos of Episodes 2 to 7 and the film still show the old drawings.
- Planned: a chapter on Darwin and natural selection between Episodes 5 and 6 (`genetics/plan/darwin.md`), not coded yet. It lists the small edits needed in Episodes 3, 5, 6, 7 and the film.
- Re-render only when asked, one episode at a time.
- One film of all seven, with chapter title cards and chapter markers, is joined by `genetics/film/merge.sh` from the finished MP4s (no new render needed).

## Status (brain)
- `brain/` is one film, The Anatomist's Notebook (24 min), in its own ink-and-watercolour style; the genetics look rules do not apply to it. Read `brain/README.md` first. Everything, picture and sound, is timed from `brain/script.txt`.
- Rendered by `.github/workflows/brain.yml` when `brain/render-request.txt` changes (about 2 hours for the full film). Facts and sources: `brain/SOURCES.md`.

## Look rules (from review)
- Read `common/DESIGN.md` before drawing or changing any scene, and finish with its check loop. In short: Keeper's Miniature style, recognisable without its label, a real place with light from one source, foreground and background, varied people, one hero shot per part, and a fresh reviewer who looks at the frames.
- Full places with their own light are in `common/sets.py`. Light and materials: `LIGHT`, `lamp()` and `mat()` in `common/film.py`. Handmade parts (bevelled blocks, lathe, yarn, stitches): `common/mini.py`.
- People and hands are smooth meshes (`common/shapes.py`), not stacked balls and rods. People have faces, hair, clothes and poses that vary (`person()` in `common/people.py`; give `v=i` in a group, or fixed looks when a person returns). They are generic: no likeness of a real person. Children have child proportions; the sleeping baby is `people.baby()`.
- Draw a thing so that it can be recognised without its label. Shared props are in `common/kit.py` (kitchen, food, liver, eye, bone, brain, telephone, floor).
- Write DNA as `DNA` for the voice; do not spell it out. No "simplified" corner labels.

## Verify before release
See "Still to verify before release" at the end of `genetics/plan/stories.md`.

## Rendering
The workflow narrates once, renders chunks on 20 parallel jobs, then joins them.
To check a change cheaply, in the episode folder: `python ../../common/narrate.py draft` (estimated timings, no voice model),
compile `common/rend.cpp` to `./rend` (command in the workflow), then `python episode.py check` (colliding or clipped text)
and `python episode.py stills <scene>` (one still per sentence, in `st/`). Episode 1 needs `PYTHONPATH=../../common` and has no `check`.
Episodes 2 onwards share `common/kit.py`; `c('words')` finds a sentence's start time, so keep those words in step with `script.txt`.

## Delivery
The video is a one-day workflow artifact named `video`; fetch it with `gh run download <run-id> -n video` (needs `*.blob.core.windows.net` allowed in network settings). Claude sessions may not create or delete releases, directly or through a workflow.

## Working agreements
- If a problem is reported: change only the affected code, show a still frame, re-render when asked.
- Each episode ends on a question the next one answers, plus a "headline decoder" card. Book analogy throughout.
- Generic figures for people (no likenesses), no victim names or crime detail, Franklin's photo drawn as a labelled illustration.
- True-story facts and sources: `genetics/plan/stories.md`.
- To render: edit `render-request.txt` (episode folder, optional scene names, change line 3 to retrigger) and push.
