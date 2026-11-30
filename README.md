# District 236

A spooky 2.5D forest adventure for the **2026 Kiroween Hackathon**.
You are a tiny ant soldier in a dark meadow full of giant spiders. Somewhere out there
is a legendary bottle of **Ant Whiskey**. Find it and survive.

**Play it in your browser:** https://rubina1978.github.io/District-236-Kiroween-Hackathon/

Main menu ![Main menu](docs/Documentation/menu.png) 
Gameplay ![Gameplay](docs/Documentation/gameplay.png) 
Game Lost ![Game lost](docs\Documentation\game-lost.png) 
Victory ![Victory](docs/Documentation/victory.png)


---

## The story

> The world has fallen into decay. Giant spiders roam the wasteland while the ant colonies
> struggle to survive. Legend speaks of a sacred bottle of Ant Whiskey hidden beyond the
> ruins. Many ants have searched. None have returned.

---

## How to play

| Control | Action |
|---|---|
| **WASD** or **Arrow keys** | Move the ant |
| **Left mouse click** | Shoot towards the mouse pointer |
| Walk into a **loot box** | Open it |
| Click the **music icon** (bottom left) | Mute / unmute all sound |
| **Esc** on Help / Credits | Back to the main menu |

- **Goal:** find the treasure chest somewhere on the map. It opens, the Ant Whiskey bottle
  rises out of it, and you win.
- **Lives:** you start with 3 lives and can collect up to 5.
- **Spiders:** they chase you and bite. A bite costs 1 life, pushes you back, flashes the
  screen red and makes you blink. For the next 2 seconds you cannot be bitten again, and
  the spiders back off.
- **Ammo:** you start with 20 shots. Each shot costs 1.
- **Loot boxes** give one random reward: +10 ammo, +1 life, or a score multiplier (x1, x2, x4 or x8).
- **Score:** each spider you shoot gives points, times your multiplier. Your **best score**
  is saved, even after you close the game.
- **The edge of the map:** the grass turns to sand and fades into dark fog. You cannot go
  past the sand.

---

## Features

- Main menu with a typewriter-style story, and an ant and a spider that turn to face each other
- Help, Credits, Game Over and Victory screens
- Mouse aiming in any direction; the ant turns to face where it shoots
- Combat feedback: 2 seconds of protection after a bite, blinking, red damage flash and knockback
- Spiders with different speeds, so most can be outrun and some cannot
- Random loot boxes, and boxes the ant cannot reach are removed from the map
- The chest is always placed far from the start, in a different direction each game
- Ending: the chest opens and the bottle floats up before the Victory screen
- Sandy map edge that fades into dark fog, so players can see where the field ends
- Saved best score (a file on the computer, browser storage on the website)
- Mute button for music and sound effects
- Browser version with a smaller map and simpler music handling, so it runs smoothly

---

## Future Features

- django based storage and leaderboard 
- sign in mechanism
- PostgreSQL to hold leaderboard
- Ghost helper for player to give a clue about the direction the bottle is at
- in-game mini-games with additional points or bonuses
- introduce different bugs alongside spiders
- introduce more loot objects some positive
- more rounds with different environment and tasks
- alternative characters to an Ant hero
- equipment collection to improve Ant's stats
- key finding to unlock the chest

## Run it on your computer

You need **Python 3.13**.

```bash
# 1. Create and activate a virtual environment (in the main project folder)
python -m venv .venv
./.venv/Scripts/Activate.ps1        # Windows PowerShell
# source .venv/bin/activate         # macOS / Linux

# 2. Install the libraries
pip install -r requirements.txt

# 3. Start the game. It must be started from inside the Game folder,
#    because the pictures and sounds are loaded from there.
cd Game
python main.py
```

On Windows, if `python` opens the Microsoft Store or says "Python was not found", start the
game with the virtual environment's Python directly:

```bash
cd Game
../.venv/Scripts/python.exe main.py
```

---

## Build the website version

The browser version is made with **pygodide**, which runs the Pygame code in the browser
using Pyodide. The finished build is in `Game/build/`.

```bash
# In the main project folder, with the virtual environment active:
cd Game
pygodide build . --canvas-width 1280 --canvas-height 720 --canvas-fit
pygodide serve .          # test it at the local address it prints
```

- After every code change, **build again**, or the website still plays the old version.
- Open the local test page in a **new** browser window (or press Ctrl+F5) so the browser
  loads the new files.
- Before building, move `Game/best_score.json` out of the `Game` folder, otherwise your own
  best score is packed into the website build.
- Every push to `main` publishes the website automatically with GitHub Pages
  (see `.github/workflows/deploy-pages.yml`).

---

## Quick commands (Windows PowerShell)

Copy these as they are. Each block starts with `cd`, so it works from any folder, and it
uses the virtual environments directly, so nothing needs to be activated first.

**Test the game on the computer**
```powershell
cd "C:/Users/rubes/OneDrive/Desktop/my coding projects/Kota256-Kiroween Hackathon/Game"
../.venv/Scripts/python.exe main.py
```

**Test the website version in the browser**
```powershell
cd "C:/Users/rubes/OneDrive/Desktop/my coding projects/Kota256-Kiroween Hackathon/Game"
Move-Item best_score.json .. -Force        # keep your own best score out of the build
& "../.venv-web/Scripts/pygodide.exe" build . --canvas-width 1280 --canvas-height 720 --canvas-fit
Move-Item ../best_score.json . -Force      # put it back
& "../.venv-web/Scripts/pygodide.exe" serve .
```
- Open the address it prints (for example `http://localhost:8000`) in a **new** browser window,
  or press **Ctrl+F5**, so the browser loads the new build.
- Click the game once so the browser allows sound.
- Press **Ctrl+C** in the terminal to stop the test server.
- If `best_score.json` does not exist yet, the two `Move-Item` lines show an error. That is fine.

**Switch back to testing on the computer**

Stop the test server with **Ctrl+C**, then run the "Test the game on the computer" block.
There is nothing to deactivate, because each command names its own Python.

**Publish (commit and push)**
```powershell
cd "C:/Users/rubes/OneDrive/Desktop/my coding projects/Kota256-Kiroween Hackathon"
git status
git add <the files you changed> Game/build
git commit -m "Describe the change"
git push
```
Always rebuild the website version before pushing a code change, and include `Game/build`.

---

## Settings you can change

All main numbers are in `Game/settings.py`, each with a short comment. Some useful ones:

| Setting | What it does |
|---|---|
| `PLAYER_SCALE` | How big the ant is drawn (1.5 = half again its picture size) |
| `PLAYER_SPEED` | How fast the ant walks |
| `SPIDER_SPEED_MIN`, `SPIDER_SPEED_MAX` | Each spider gets a random speed between these |
| `INVULNERABLE_MS` | Protection time after a bite, in milliseconds |
| `KNOCKBACK_DISTANCE` | How far a bite pushes the ant |
| `SPIDER_PERSONAL_SPACE` | How far spiders back off while the ant is protected |
| `CHEST_MIN_DISTANCE` | Smallest distance between the start and the chest |
| `EDGE_OF_MAP`, `EDGE_FADE_TILES` | Colour and width of the sandy edge |
| `OUTSIDE_FOG`, `FOG_FADE_PIXELS` | Colour, strength and softness of the fog outside the map |
| `GROUND_ROWS`, `OBJECT_ROWS` ... | Map size (smaller on the website) |
| `BOTTLE_NAME`, `GAME_TITLE` | Names shown in the game |

---

## Project structure

```
Game/
  main.py                 main loop: menus, gameplay, drawing
  settings.py             all shared numbers and colours
  GameScripts/
    Player/               the ant (movement, shooting pose, lives, knockback)
    Enemies/              spiders and the spider pool
    weapons/              bullets and shooting
    Environment/          map, ground tiles, trees, boxes, chest
    Sprites/              camera drawing, y-sorting, fog
    UI/                   menus, screens, reward popup, damage flash
    EndGame/              the bottle reveal
    health.py, items.py, score.py
  Assets/                 artwork and audio
  build/                  the website version (made by pygodide)
index.html                the website landing page
```

---

## Built with

- [Python 3.13](https://www.python.org/) and [Pygame](https://www.pygame.org/) (pygame-ce)
- [pygodide](https://pypi.org/project/pygodide/) and Pyodide for the browser version
- GitHub Pages for the website
- [Kiro](https://kiro.dev/) (IDE and AI assistant) throughout development

---

## Team

- **Hana** ([@Rubina1978](https://github.com/Rubina1978)): project owner, gameplay,
  integration, menus, combat balance, ending, website deployment
- **Dylan** ([@DylanAustin-TheDreamer](https://github.com/DylanAustin-TheDreamer)): ant artwork
  and animation, spiders, camera and lighting, interface, music and sound, website design

Full credits, including all artwork and audio sources and licences: [Credits.md](Credits.md)

---

## Bugs

Known and fixed bugs are tracked in the Issues tab:
[closed bugs](https://github.com/Rubina1978/District-236-Kiroween-Hackathon/issues?q=is%3Aissue+state%3Aclosed+label%3Abug)

---

## Inspiration and disclaimer

District 236 is a fan-made, non-commercial hackathon project inspired by *Kota 236*, a 2001
promotional game by the Czech company Jan Becher (Becherovka). It is not affiliated with or
endorsed by Jan Becher. The loot boxes use a made-up company, "Pennine", as satire.
