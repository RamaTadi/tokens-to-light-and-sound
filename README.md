# Tokens to Light and Sound

Animated, narrated learning videos, written as code by AI.

Each topic has its own folder. Videos are not stored here: the code renders them.

- `common/` - C++ renderer, scene library, narration
- `genetics/` - a seven-part series (plan in `genetics/plan/`, episode 1 ready)

## Render

Edit `render-request.txt` and push, or run the **render** workflow by hand.
Line 1 is the episode folder. Line 2 (optional) lists scene names for a short test.
The finished MP4 is published as a temporary `delivery` release; delete it once downloaded.
