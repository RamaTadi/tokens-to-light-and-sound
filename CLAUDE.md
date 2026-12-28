# Project notes

Public repo: keep personal details, work material and private links out. Commit code and text only, never video, audio or voice models.

## Goal and style
- Bottom-up explanations so a newcomer is never confused by science headlines. English narration with captions.
- One folder per topic. Voice: Kokoro `af_heart`, speed 0.95. 1080p30.
- Weave true stories into the narration. Do not recreate real company logos; write names as text.
- DNA helix must be right-handed.

## Status (genetics)
- Eight episodes: 1 Book, 2 Recipes, 3 Reader, 4 Typos, 5 Superpowers, 6 Darwin's Missing Page, 7 AI Reads the Book, 8 Editing the Book. (Until 2026-12-27 there were seven: AI was 6 and Editing was 7.)
- All eight are coded in the style the owner chose, **Keeper's Miniature**: a handmade world of felt, yarn, clay and painted wood. People stand in full rooms; diagrams hang in front of quilted felt.
- The concepts were reviewed for technical errors and the scripts for storytelling before the scenes were redrawn (2026-12-27). Facts and sources: `genetics/plan/stories.md`.
- Re-render only when asked, one episode at a time.
- The film of all episodes with title cards is joined by `genetics/film/merge.sh` from the finished MP4s. At full quality all eight are about 670 MB, over the shared folder's limit of about 500 MB, so it compresses the joined film slightly.

## Look rules (from review)
- Read `common/DESIGN.md` before drawing or changing any scene, and finish with its check loop. In short: Keeper's Miniature style, recognisable without its label, a real place with light from one source, foreground and background, varied people, one hero shot per part, and a fresh reviewer who looks at the frames.
- Full places with their own light are in `common/sets.py` (hero sets) and `common/rooms.py` (kitchen, clinic, garden, study, laboratory, cabin, island). Animals are in `common/creatures.py`. Light and materials: `LIGHT`, `lamp()` and `mat()` in `common/film.py`. Handmade parts (bevelled blocks, lathe, yarn, stitches): `common/mini.py`.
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
