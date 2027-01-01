# The Anatomist's Notebook

One film that introduces the words popular brain books use. Every part gets **a place, a picture and a job**.
The idea: a brain name is either a *picture* (hippocampus = seahorse) or an *address* (pre-frontal = front of the front).

- `script.txt` - narration with drawing cues in `{...}`; the whole film is timed from it
- `build/` - anatomy from public atlases, sculpted name-pictures, pen strokes traced over them, lettering, voice
- `web/` - the ink and watercolour engine (three.js); draws any moment of the film
- `SOURCES.md` - facts, word origins and data sources

Render: edit `render-request.txt` (`full`, or scene names for a test) and push. The films are workflow artifacts, kept for one day.
Check locally: in `build/` run the scripts in the order of `.github/workflows/brain.yml` (`narrate.py draft` needs no voice model), then
`node render.mjs cues <scene>` for one still per cue, or `node render.mjs still 12.5,40`.
