# District 236: Product Overview

District 236 is a spooky 2.5D forest adventure built for the Kiroween hackathon. The atmosphere is inspired by the original Point256 (Kota256) - promotional game of Czech liquer company Jan Becher from 2001 making a traditional Czech liquer Becherovka. Kota 236 won second place in the 2001 edition of the competition. District 236 is a fan-made, non-commercial project and is not affiliated with Jan Becher.

## Core idea (as built)
- The player controls an **ant** soldier in a dark meadow. The map edge is a sandy strip that fades into dark fog.
- **Spiders** are the enemies. They chase the ant and bite; each has a random speed.
- The ant **shoots** towards the mouse pointer. Ammunition is **limited** (starts at 20).
- **Loot boxes** give a random reward: +10 ammo, +1 life, or a score multiplier (x1, x2, x4, x8).
- **Lives:** start with 3, up to 5. After a bite the ant is protected for 2 seconds (blink, red flash, knockback) and spiders back off.
- **Goal:** find the treasure **chest**, placed far from the start. It opens, the **Ant Whiskey** bottle floats up, then the Victory screen shows.
- **Score:** points for each spider, times the multiplier. The best score is saved (a file on the computer, browser storage on the website).
- **Screens:** main menu (typewriter story, ant and spider turning to each other), Help, Credits, Game Over, Victory.
- **Website version:** playable in the browser via GitHub Pages (smaller map, looping music).

## Not built (ideas for later)
- A **ghost** character giving hints.
- A locked chest that needs keys from loot boxes.
- A public leaderboard (would need a server and database).

## "2.5D" means
Flat 2D Pygame sprites with a sense of depth (isometric map, y-sorting, lighting). It does NOT mean a 3D engine. Do not introduce 3D libraries.

## Scope rules
- This is a hackathon project. Prefer a small, finished, playable game over a large unfinished one.
- Do not add features that are not requested.
- Keep the names "District 236" and "Ant Whiskey"; do not use real brand names.

## Team
- **Hana** (project owner): main game development and integration, menus, combat balance, ending, website deployment.
- **Dylan** (left the team before the end): ant artwork and animation, spiders, camera and lighting, interface, music and sound, website design.
