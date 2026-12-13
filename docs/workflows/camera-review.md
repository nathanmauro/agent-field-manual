# Can I still see the far wing?

<!-- site:summary -->

In a lacrosse game I’m building, the player with the ball was too small on a phone. Zooming in
cut a receiver out of the picture. Here’s how I checked an agent’s camera change against the
same plays with the old camera.

<!-- /site:summary -->

The assignment was to change what I could see at the opening of a possession. Leave the players,
the pass targets and the simulation where they were. I wanted to be able to tap either wing.
Moving a receiver closer to the ball would have made a great screenshot and a different game.

## What counted as big enough

The brief asked for at least 44 CSS pixels at the ball carrier. A player can crouch, so the test
projects a six-foot vertical line at the player’s position. That gives the camera a consistent
ruler. It doesn’t tell me how tall a bent player looks or how easy the player is to tap.

The new camera moved back, lowered its angle and used the width of the screen. These are the
median projected heights from the December 12 candidate report, with 64 starts per mode. The
numbers below are for the opening view that fills the screen.

| Portrait viewport | Ball carrier, before → after | Far wing, before → after |
| ----------------- | ---------------------------: | -----------------------: |
| 360 × 640         |             36.06 → 51.42 px |         31.19 → 47.30 px |
| 412 × 915         |             41.51 → 51.31 px |         36.77 → 47.59 px |

A median could hide the one formation that broke the view. The smallest carrier measurement in
the run was **44.30 px**. Three deliberately broken versions failed the checks as intended.

## Two checks I’d keep

**Turn the change off.** I kept a frozen build and asked for a switch that would restore it.
With the switch off, the comparison matched 91,836 transformation matrices and all 54 WebGL
buffer and image checks. The candidate also matched the desktop and landscape comparisons.
That gave me a way to separate the camera work from the other changes going on that night.

**Run the failure on the old build.** An older equipment test still failed on a player pose.
It failed the same way on the frozen build. I kept the failure in the handoff. Blaming the
camera would have sent the next session to the wrong file.

## Where the report ended

This was a headless browser run. The goal still looked stretched in wide formations.
The handoff called for another look at the gloves after the equipment changes came together
and a physical phone check. Those questions were still open when these numbers were recorded.

[Write a handoff](../../templates/HANDOFF.md) · [Back to the manual](../guide.md)
