# Design rules for every scene

Read this before drawing or changing a scene. The aim: a viewer understands the picture with the sound off, and wants to pause it to look around.

## The style: Keeper's Miniature
Chosen by the owner from four versions of the same three scenes. Every shot looks like a small world built by hand from felt, yarn, clay, paper, brass and painted wood, and photographed close up.
- **Palette**: walnut, brass and cream, with teal, coral, ochre and plum as accents. Muted cloth behind, clear colour on the subject.
- **Light**: one warm key light from the upper left, a cool violet fill, small lamps, a warm edge light.
- **Shape**: turned, stitched, rounded. No knife edges.
- **Mood**: precious and calm, by night lamp or morning sun.

What each idea is made of, so that it looks the same in every episode:

| Idea | Made of | Code |
|--|--|--|
| DNA as a long thread | two-ply yarn | `mini.twist`, `thread()` in Episode 1 |
| DNA as letters | beads and dowels, right-handed | `mini.helix`, `film.dna`, `kit.duplex` |
| Cell | felt bowl with a stitched rim, on a work table | `sets.cell_inside` |
| Nucleus | purple bowl in the cell; as a story, the library | `sets.library` |
| Proteins | clay beads in an embroidery hoop | `_hoop()` in Episode 1 |
| Protein spools | turned spools wound with thread | `SPOOL` in Episode 1 |
| History | a small laboratory with wooden floor and bench | `sets.lab`, `bench`, `easel` |
| Baby's room | painted cot, knitted blanket, braided rug | `sets.nursery` |
| Everyday and story rooms | kitchen, clinic, garden, study, night laboratory, island, tabletop | `common/rooms.py`, table below |
| Natural selection | a turned wooden sieve; beads fall through | Episode 6 |
| Family tree of life | branching yarn with a small lamp at each tip, no top species | `tree()` in Episode 6 |
| Moths, finches, mice, chicken, fish, bear, apes, cactus, mosquito | felted wool, black bead eyes, true proportions | `common/creatures.py` |
| Old voyages | a ship's cabin with lantern and portholes | `rooms.cabin` |
| Letter blocks | painted wooden cubes | `rooms.block`, `rooms.base` |
| Diagram shots | the parts hang in front of quilted felt | automatic, see below |

### Rooms
`rooms.frame(prims, room, eye, tg, lab=lab)` finishes a shot inside a room, and puts a dark plate behind every label so that it can be read against a wall. `eye` near (0,.8,18.5) and `tg` (0,.1,0) fit every room.
- `kitchen_room(u,time)`, `clinic(u,time,bed,x)`, `garden(u,time)`, `study(u,time,wall,boards,x)`, `night_lab(u)`, `cabin(u)`, `isle(u,dry)`, `tabletop(u)`; `x` moves the window. `sets.library(u,False,False)` is the hall without the girl and the helix.
- Furniture: `table`, `stand`, `chair`, `pendant`, `rug`, `plant`, `potted`.
- The floor is at y = -3.8 (`FL`). `person(x,kind,colour,1.4,FL,z)` puts the shoes on the floor; for steps or the library use `stood()` from Episode 7 or 8.
- Remember people in pain or who died with an empty chair or room, not with a figure.

Numbers that make it work:
1. A shot without a place of its own gets the quilted felt cloth by itself: pass only two colours as `bg` (`BLUE`, `WARM`, `DARK`, `ROOM`, `TEAL`, `RED`). The cloth takes a soft shadow from everything in front of it.
2. A full place passes its light as the third part of `bg`. Drama: key (2.7,2.1,1.35), fill (.10,.11,.24). Tender: key (2.45,1.85,1.28), fill (.30,.28,.40).
3. `lamp(place, colour, reach)`: reach 3 to 5 in a small set, 8 to 13 in a room; colour near (1,.6,.27). Keep unseen lamps at least 4 units from a wall, or they leave a bright spot. Pair a visible lamp with a small `glow` (.16 to .3).
4. Bevel everything (`mini.blocks`, radius .03 to .1) and turn posts on a lathe (`mini.lathe`).
5. Show the handwork: stitches .1 to .2 long and .02 thick, felt fibres .06 long (`mini.fuzz`), hundreds of small things with varied size and tone.
6. One material for each thing, `mat(P, name)`: clay, cloth, knit, paint, wood, paper, skin. Only on things that stand still; a moving object would slide through the pattern.
7. Macro lens: focus on the subject; `ap` 1.6 to 2.6 for a deep set, 4.2 for a portrait, 6.5 for a tabletop. View 31 to 43 degrees high.
8. The subject is the palest, brightest or most saturated thing. Surroundings are two stops darker, or plain cream.
9. Skin: `mat(P,'skin')`, soft shadows, rosy cheeks, fine strands of hair. No pillow or loose toys in a cot.

## 1. Decide the shot first
Write these five lines before any code, as a comment above the scene:
- **Idea**: the one thing this shot must make clear.
- **Subject**: the object that carries it, and the three to five features that make it recognisable without a label.
- **Place**: where it is. A room, a hall, a table top. The felt cloth is for diagrams.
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
- Three layers: something near the camera, the subject, and something behind it. Use the prepared places in `common/sets.py` (`library`, `cell_inside`, `nursery`, `lab`) or build one the same way.
- Everything stands on something, and touches it. People always get a floor. Travelling parts ride on a cord.
- Show scale: a small person in a large hall, a cell beside a hair.
- One **hero shot** per episode part: a full place with its own light, held for at least four seconds. Quiet diagram shots in between make it stronger.

## 4. Light and surface
- Light is the third part of the background: `bg=(edge, centre, dict(dir=…, key=…, fill=…, shadow=…, haze=…, reach=…, exposure=…))`. Only list what differs from `LIGHT` in `common/film.py`.
- Warm key light against a cooler fill. One main direction. Shadows on (`shadow=1` in a full place).
- `haze` from .2 to .8 shows sunbeams. It only works when walls block the rest of the light, so close the room.
- `reach` must cover the whole place, or shadows stop at an edge.
- Polished floors: gloss from 1.1 to 1.45. Split large floors into tiles: one huge triangle that passes behind the camera is not drawn.
- Glow is for the one thing that matters. If three things glow, none does.

## 5. Picture and text
- One subject, off centre or framed by lines that lead to it. Leave room for the title and two caption lines (the lowest 180 pixels).
- Three main colours per shot. Keep the letter colours (A green, T pink, C blue, G yellow) for DNA only.
- Labels are short, sit beside their object and never cover a face. Keep windows, lamps and pale things out from behind them.
- Camera moves are slow and eased. Move towards the idea.

## 6. Check loop (this is what makes the quality repeat)
1. `python episode.py check` for text that collides or is cut off.
2. Render one still per sentence and look at each at full size.
3. Render six frames across one second wherever something moves.
4. Give frames, without the script, to a reviewer who has not seen the code (a small, cheap model is enough). Ask: What is this object? What looks wrong, cheap or empty? What one change would help most? Score 1 to 5 for recognisable, depth, light, variety, and calm layout.
5. Redraw everything below 4, or named wrongly. Check facts against the script before taking a suggestion. Repeat until no shot is below 4.
6. Show before and after stills. Render the video only when asked.
