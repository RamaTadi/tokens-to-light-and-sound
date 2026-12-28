# Tokens to Light and Sound

Animated, narrated learning videos, written as code by AI.

Each topic has its own folder. Videos are not stored here: the code renders them.

- `common/` - C++ renderer, scene library, narration
- `genetics/` - an eight-part series (code for all eight episodes; plan and sources in `genetics/plan/`)

## Render

Edit `render-request.txt` and push, or run the **render** workflow by hand.
Line 1 is the episode folder. Line 2 (optional) lists scene names for a short test.
The finished MP4 is a workflow artifact, kept for one day.
