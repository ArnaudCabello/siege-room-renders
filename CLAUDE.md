# Siege room renders

Rebuild rooms of Rainbow Six Siege maps in Blender, accurately, and show setups and plays in them.

- One room, and there is footage of somebody standing in it: the skill `room-from-gameplay` (`.claude/skills/room-from-gameplay/SKILL.md`).
- Several rooms, a floor, or where everyone was: `room-from-blueprint` (`.claude/skills/room-from-blueprint/SKILL.md`).
- Both exist: the blueprint gives walls, doors and sizes; frames give the look and the heights.

First time on a computer: `python tools/selftest.py`.

Rules:
1. **Measure, never guess.** Every wall, door and window comes from a frame or the blueprint. Never build a room from memory.
2. **The check picture comes before any animation.** Look at it at full size yourself, then show it to the user.
3. Look at every render you make. "The script ran" is not a result.
4. Say what is a stand-in and what no source showed.
5. New rooms go in `rooms/<name>/`. Leave `examples/` as it is. Recordings and rendered frames stay out of git (`work/`, `out/`).
6. Long renders run in the background. They continue where they stopped.
