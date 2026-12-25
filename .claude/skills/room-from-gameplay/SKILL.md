---
name: room-from-gameplay
description: Rebuild one room of a Rainbow Six Siege map as a small, accurate 3D model in Blender, measured from gameplay frames, and drop a setup or strat into it piece by piece on the speaker's words. Use this whenever someone wants a 3D render of a room, a setup, a hold or a callout shown in 3D, says "recreate the room", "3D room", "show the strat", or gives a recording of a player explaining one room. For several rooms, a whole floor or player positions, use room-from-blueprint.
---

# A room, measured from gameplay

**The room is measured off the player's own frames, and it isn't finished until the model, seen from the player's camera, lies on the player's picture.** A version built from memory of the room was rejected as "very off"; the measured one was right.

The bar: `examples/villa-closet/`. Look at `check.jpg` (left the game, right the model) and `preview.mp4` before you start. `points.json`, `room.json`, `room.py` and `textures.py` are how it was made.

**Worth it when** the plan is about one room, is said piece by piece over 5 to 10 seconds, and the recording sees the room from several sides. Not for one gadget, a fight across rooms, or a room somebody only runs through.

`tools/room_model.py` does everything between the judgements. Every step ends with `VERDICT:` and `NEXT:`.

## 1. Find the frames

Look at every second the player spends in the room, and choose **8 to 12**:
- from both ends and the middle, every wall at least twice, from places metres apart. Two pictures from one spot measure nothing;
- frames holding several corners at once: wall meets floor, corners of doors and windows, posts, shelf ends;
- one where the player stands upright: their eye height (1.62 m, an assumption) sets the scale. Crouching and leaning is fine in the others;
- one after each change that matters (a wall reinforced, a rotate opened), and one showing each gadget where it was placed;
- never while aiming down a sight (a different lens), turning fast (smear) or flashed.

Write one line per wall: what it is, and which frame proves it. If frames contradict what the user says, tell them; don't settle it silently.

```
python tools/room_model.py new    rooms/<name> --source <recording>
python tools/room_model.py frames rooms/<name> 130.5 134 141.2 ...
```

## 2. Read the corners

From `work/g<t>.jpg` (the frame, brightened, with a pixel grid) into `points.json`, 5 to 18 a frame. A point is written with the room's unknown sizes (`"door R top": ["d1", "0", "dz"]`), so one door seen in five frames is one door. `null` where the HUD or webcam hides one of the two numbers. Give each frame a rough guess of where the player stands and looks. `ties` hold a size no frame decides. Copy the form of the closet's file.

## 3. Solve

`python tools/room_model.py solve rooms/<name>` finds the room's sizes, the lens and every camera together. It passes at a median of 8 px or less with at most 5 % of points over 30 px (the closet: 120 points, 12 frames, 4.8 px). Then look at `points.jpg`. A point far off is nearly always a misread corner, or two corners under one name. A size it says no reading decides has a meaningless number: leave it out.

## 4. The walls' own pictures

`rect` cuts each wall listed under `walls` out of the frames, square on, 200 pixels a metre. Cover the gun, HUD, webcam and players with a clean stretch of the same wall or another frame (`textures.py` shows how; its source frames aren't in the repo). Floors are usually hidden by the gun: draw them in code in the frame's colours. Put the results in `tex/`.

## 5. Build room.py

Start from the closet's. Every size comes from `room.json`, none by eye. It answers two calls:
- `-- check <frame> <out.png>`: full height, with ceiling, from the solved camera of that frame;
- `-- anim <outdir> <from> <to>`: the cut-away, near walls low and roof off, with the gadgets.

`-- still <out.png> <seconds>` gives one picture of the cut-away.

Model: walls, openings, posts, window bars, frames, reinforced panels, holes, shelves, rug and floor. A stand-in is fine for clothes and boxes, rooms beyond the door, the exact torn edge of a hole, and the player (a plain piece on a stand). Say which are stand-ins.

## 6. The check that decides

`python tools/room_model.py check rooms/<name>` puts at least four frames beside the model from the same camera, in `check.jpg`. At full size, pair by pair: is every opening, corner, bar and shelf in the same place? Wrong: a door on another wall, a window too few, shelves in the wrong bay, an edge visibly shifted. Allowed: other light, simpler clothes. Mend and repeat until it holds. **The tool can't judge this; you must look.** Then show the user, with a list of what still differs. Only then animate.

## 7. The setup

- **Each piece lands on its word.** Get the word times from a transcript. A piece falls 0.34 s, touches, makes one small bounce; start it 0.2 s before the word. The model is there from second 0, assembled in half a second. The camera drifts 5 degrees in all.
- **Gadgets go where the frames show them.** If the words and the frames disagree, follow the words and say so.
- **Gadgets 1.4 to 1.75 times life size**, or they are specks. Shapes recognisable without a label.
- **Few labels**, white with a dark soft edge, no box; each arrives with its piece.
- **View:** the side from which the door and the window both show.
- No glow, rings, pulsing zooms or text explaining what a gadget does.

In the closet's `room.py` the pieces and their times are the table `IT`; the end time 8.4 in `pose()` is the length in seconds.

## 8. Render and lay it over the video

```
python tools/room_model.py anim rooms/<name> --count <seconds x 59.94>
python tools/overlay.py rooms/<name>/work/anim out.mov --labels rooms/<name>/labels.json
python tools/overlay.py rooms/<name>/work/anim out.mp4 --labels rooms/<name>/labels.json --over video.mp4 --start 130.5
```

1300x800, about 2 s a frame on an RTX 5080, so 8 seconds took about 20 minutes. If it stops, run it again. By default the model sits right of the middle, leaving the lower left for a webcam (`--at` moves it). Look at six stills at full size before calling it done, and tell the user you have not seen it moving.

## Say in the report

What proves each wall; the median error; what contradicted what; which gadgets are placed by words and not by a frame; the stand-ins; what no frame showed.

## Not proven

One room has been made this way. Building `room.py` was done by Claude Opus; smaller models are untested.
