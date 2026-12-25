# Siege room renders

Rebuild a room of a Rainbow Six Siege map as a small, accurate 3D model, and show a setup or a play in it. Made to be handed to an AI agent (written for Claude Code): you tell it which room, it does the work in Blender with the instructions and tools in here.

| | |
|---|---|
| ![closet](examples/villa-closet/still.jpg) | ![church](examples/clubhouse-church/still.jpg) |
| **From gameplay:** measured off 12 frames of someone standing in the room | **From a blueprint:** traced from the official floor plan |

A finished one, moving: [examples/villa-closet/preview.mp4](examples/villa-closet/preview.mp4)

## Set up

1. Install [Blender 4.5](https://www.blender.org/download/lts/4-5/), Python 3.10 or newer, and [ffmpeg](https://ffmpeg.org/download.html). A graphics card matters: on an RTX 5080 a frame takes about 2 seconds, on a processor alone many times that.
2. In this folder: `pip install -r requirements.txt`
3. `python tools/selftest.py`. It says what is missing. If it can't find Blender, set the `BLENDER` environment variable to Blender's program file.
4. Open this folder in Claude Code. The skills load by themselves. Other agents: point them at `AGENTS.md`.

## Ask for something

> Here's a recording, `D:/clips/villa.mp4`. From 2:10 to 2:40 I explain my setup in the walk-in closet. Rebuild the room and drop each gadget in as I say it.

> Here's the Clubhouse 2F blueprint. Build Church and Bike as a 3D board so I can show where everyone was.

You need to bring one of these:
- **for a room from gameplay:** a recording where somebody stands in the room and looks at every wall, best 1080p or higher;
- **for a map area:** its floor plan. Ubisoft offers blueprints on its map pages. Check that the plan is newer than the map's last rework.

## What to expect

- Not one click. The closet took an agent about 72 minutes, 40 of them rendering. It was done with a strong model (Claude Opus); smaller ones are untested.
- Each room is its own Blender script. The agent writes a new one, starting from an example.
- The agent shows you a check picture (its model beside the real thing) before it animates. Look at it. That check is the whole point.
- The gameplay method has been used on one room so far, the blueprint method on a few. Expect rough edges.

## What's in here

```
.claude/skills/     the instructions: room-from-gameplay, room-from-blueprint
tools/              room_model.py (measure a room), blueprint_check.py, overlay.py (put it on a video), selftest.py
examples/           two finished rooms with everything needed to render them
```

## Whose is what

An unofficial fan project, not connected with Ubisoft. Rainbow Six Siege, its maps, the blueprint in `examples/clubhouse-church/` and the wall pictures and gameplay crops in `examples/villa-closet/` are Ubisoft's; they are here only to show the method. No game models are included. The font is Barlow Condensed (Open Font License, `assets/fonts/OFL.txt`).
