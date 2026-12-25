---
name: room-from-blueprint
description: Build one or more rooms, or part of a floor, of a Rainbow Six Siege map as a 3D board in Blender, traced from the official blueprint so walls, doors and sizes are right, and get the screen position of any spot on it so players, runs and shots can be drawn on top. Use this whenever someone gives a blueprint or floor plan, wants a 3D map, a 3D tactics board, to show where everyone was, or says the size or shape of a 3D room is off. For one room with a setup explained in it and only gameplay to go by, use room-from-gameplay.
---

# Rooms, traced from the blueprint

**Walls, doors, breakable walls and sizes come from the blueprint's own pixels, never from how big a room looks in gameplay.** Boards judged from frames came back as "the dimensions look off"; the traced ones were approved.

The bar: `examples/clubhouse-church/` (`check.jpg`, `still.jpg`). Its `model.py` is the starting point for a new one.

## 1. The blueprint

Get the floor's plan from the user or Ubisoft's map page. Check it is newer than the map's last rework: some published plans show rooms that no longer exist. If only an old one exists, say so and stop. Crop it to the area with a margin and save it as `rooms/<name>/blueprint.png`. Don't scale it again afterwards: its pixels are your coordinates.

## 2. Read it

- One unit = 100 blueprint pixels. x goes right, y goes DOWN on the picture; the helpers in `model.py` turn y round (`-y / 100`), so you write plain pixel positions everywhere.
- Scale: a normal door opening gives it. In the example a door is 55 px, so about 50 px is a metre.
- Read edges from the pixels, not by eye: load the picture, walk along a row or column, and note where white starts and ends. Do this for the inside and outside of every wall and both ends of every door.
- White = solid wall. Yellow and black stripes = breakable wall; black squares in them are studs. A grey bar with ticks = door. A chequered square = hatch; decide whether it is in this floor or in the ceiling.
- Write the outlines you will check (rooms, doors, the biggest furniture) into `lines.json`, lists of `[x, y]`.

## 3. Build model.py

Copy the example's and replace the parts between the `# ----` headings. Useful helpers: `wall`, `soft` (breakable), `box`, `cyl`, `poly`, `pic` (a picture on a surface), `chair`, `seat`, `armchair`, `lamp`.

- **Furniture:** place and size off the blueprint's photo, look and height off gameplay frames. If you have no frames, keep it simple and say so.
- **Wall heights:** the far wall tall enough for what hangs on it, side walls lower, near walls cut low so you see in.
- **Light and colour:** bright enough to read at phone size; the game's own rooms are darker.
- **The camera** has no perspective, stands on one side and looks down about 52 degrees. Turn it (`yaw`) so the action faces the viewer. **A turn, never a mirror:** check that left and right are still right by comparing with the plan.
- The camera block finds the largest size that leaves the left side free for a webcam and the bottom for captions. Change those limits, and the corner points in `L`, to your room and frame.
- **Several floors:** one model per floor. Line them up by something on both plans (a stair, a hatch, an outside corner), and check it.

```
python art.py out                                          pictures for rugs and banners, if any
blender -b --python-exit-code 1 -P model.py -- out <name> 32 50     a quick half-size look
blender -b --python-exit-code 1 -P model.py -- out top 32           from straight above, for the check
```

`top` must keep the blueprint's shape: its size, `ortho_scale` and `look` are the blueprint's (twice its pixels, its width, its middle).

## 4. The check that decides

`python tools/blueprint_check.py blueprint.png out <name> check.jpg --lines lines.json`

At full size: does every wall, door, stud and large piece of furniture lie on the blueprint's, in the overlay and in the finished view? **The tool only makes the picture; you must look.** Mend, repeat, then show the user the check and one still. Get a yes before animating or rendering a whole video.

## 5. Put players on it

The final still is `<name>.png` (3840x2160, clear background). `<name>.json` says where any spot is on a 1920x1080 picture:

```
X = o[0] + x*ex[0] + y*ey[0] + z*ez[0]      x, y = blueprint pixels, z = height in units
Y = o[1] + x*ex[1] + y*ey[1] + z*ez[1]
```

Because the camera has no perspective this is exact everywhere, so faces, names, runs and shots are drawn in 2D over one still (Pillow, or an editing program); nothing needs rendering again when somebody moves. What worked:
- Positions come from each player's own screen (the room name on the HUD, what they face, the kill feed), not from what they say afterwards.
- Everyone stays on the board; someone who vanishes reads as dead.
- People nearer the camera are drawn later, over those behind.
- Show where everyone is, then the play, then take it away.
- If a position is a guess, ask the user.

## Say in the report

Which blueprint and its date, what was read off it, what came from frames, what is a stand-in, what still differs in the check.
