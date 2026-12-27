# Design rules for every scene

Read this before drawing or changing a scene. The aim: a viewer understands the picture with the sound off, and wants to pause it to look around.
Two things lift a picture: real detail in the shapes, and light that comes from somewhere. Code can do both.

## 1. Decide the shot first
Write these five lines before any code, as a comment above the scene:
- **Idea**: the one thing this shot must make clear.
- **Subject**: the object that carries it, and the three to five features that make it recognisable without a label.
- **Place**: where it is. A room, a hall, the inside of a cell. Plain blue space is for diagrams only.
- **Light**: the source (window, lamp, glow), its direction and colour.
- **Move**: what the camera or the subject does, and why.

## 2. Shapes
- Test every object with its label hidden. If it could be something else, add the feature that is missing. A liver needs its two lobes and gall bladder; a kitchen needs a stove, pot, tap and jars.
- Smooth blended meshes (`shapes.mesh`), not stacks of balls and rods, for anything soft or living.
- Look up the real proportions first. A baby's head is a quarter of its length; a toddler's is a fifth.
- Never repeat one figure. Vary skin, hair, clothes, pose, age and height (`person(..., v=i)`). Same for books, cells and plates: vary size, colour and tilt.
- Children look like children. Figures are generic: no likeness of a real person.
- Science wins over beauty: right-handed DNA, true counts, true relative sizes. If something is not to scale, say so in the narration or a label.

## 3. Place and depth
- Three layers: something near the camera, the subject, and something behind it. Use the prepared places in `common/sets.py` (`library`, `cell_inside`, `nursery`) or build one the same way.
- Everything stands on something, and touches it. No floating people or furniture unless floating is the point.
- Show scale: a small person in a large hall, a cell beside a hair.
- One **hero shot** per episode part: a full place with its own light, held for at least four seconds. Quiet diagram shots in between make it stronger.

## 4. Light and surface
- Light is the third part of the background: `bg=(edge, centre, dict(dir=…, key=…, fill=…, shadow=…, haze=…, reach=…, exposure=…))`. Only list what differs from `LIGHT` in `common/film.py`.
- Warm key light against a cooler fill. One main direction. Shadows on (`shadow=1` in a full place).
- `haze` from .2 to .8 shows sunbeams. It only works when walls block the rest of the light, so close the room.
- `reach` must cover the whole place, or shadows stop at an edge.
- Give still objects a material: `mat(P,'wood' | 'cloth' | 'plaster' | 'tissue' | 'stone')`. A moving object would slide through the pattern.
- Polished floors: gloss from 1.1 to 1.45. Split large floors into tiles: one huge triangle that passes behind the camera is not drawn.
- Glow is for the one thing that matters. If three things glow, none does.

## 5. Picture and text
- One subject, off centre or framed by lines that lead to it. Leave room for the title and two caption lines (the lowest 180 pixels).
- Three main colours per shot. Keep the letter colours (A green, T pink, C blue, G yellow) for DNA only.
- Labels are short, sit beside their object and never cover a face.
- Camera moves are slow and eased. Move towards the idea.

## 6. Check loop (this is what makes the quality repeat)
1. `python episode.py check` for text that collides or is cut off.
2. Render one still per sentence and look at each at full size.
3. Render six frames across one second wherever something moves.
4. Give frames, without the script, to a reviewer who has not seen the code (a small, cheap model is enough). Ask: What is this object? What looks wrong, cheap or empty? What one change would help most? Score 1 to 5 for recognisable, depth, light, variety, and calm layout.
5. Redraw everything below 4, or named wrongly. Check facts against the script before taking a suggestion. Repeat until no shot is below 4.
6. Show before and after stills. Render the video only when asked.
