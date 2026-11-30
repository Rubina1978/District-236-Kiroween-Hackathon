# District 236: Technical Guidelines

## Stack
- Python 3.13 with Pygame (the desktop `.venv` uses pygame 2.6.1; `requirements.txt` lists pygame-ce and pygodide).
- pygodide + Pyodide for the browser version; GitHub Pages hosts the website.
- Git and GitHub for version control.
- Do NOT replace Pygame with another engine.
- Avoid new dependencies. If one seems necessary, explain why and ask first.

## Environment
- Windows, PowerShell. The project folder is in OneDrive (avoid renaming it; the venvs store absolute paths).
- Desktop virtual environment: `.venv` (pygame). Build environment: `.venv-web` (pygame-ce, pygodide). Keep them separate.
- On this computer plain `python` is the Microsoft Store stub, so use the venv's Python explicitly.
- Run the desktop game: `cd Game` then `..\.venv\Scripts\python.exe main.py`
- Never run the game as a long-running background process from the agent. Ask the user to run it and report what they see.
- When testing headless, set `SDL_VIDEODRIVER` / `SDL_AUDIODRIVER` only inside the test process, never in the user's shell.

## Website build
- Build from `Game/`: `pygodide build . --canvas-width 1280 --canvas-height 720 --canvas-fit`
- Move `Game/best_score.json` out of `Game/` before building, so it is not packed into the build.
- Test the build locally from `Game/`: `& "..\.venv-web\Scripts\pygodide.exe" serve .` The user must run this (it does not exit; stop with Ctrl+C) and open the address in a new browser window or press Ctrl+F5.
- To go back to desktop testing: stop the server with Ctrl+C, then `..\.venv\Scripts\python.exe main.py` from `Game/`. No venv activation needed when using these full venv paths.
- The README has a "Quick commands" section with copy-paste blocks for all of this; keep it in sync.
- Rebuild after every code change, otherwise the website plays the old version. Pushing to `main` deploys automatically.
- `settings.RUNNING_ON_WEB` (`sys.platform == "emscripten"`) switches web-only behaviour: smaller map, looping music, Quit returns to the website, best score in `localStorage`.
- Browser-only modules (`js`) must be imported inside the function that uses them, never at the top of a file.

## Pygame conventions
- The main loop in `main.py` is `async` (needed by the browser) and must keep its `await asyncio.sleep(...)`.
- Use `dt` for movement so speed does not depend on frame rate.
- Use `pygame.Rect` for positions and collisions.
- Load images once at start-up, not every frame. Use `convert_alpha()` for PNGs with transparency.
- Put constants in `settings.py`, not scattered as magic numbers.

## Code style
- Follow PEP 8. Use clear names and short functions.
- Add short comments that explain why, in simple language.
- Keep working code intact; extend it in small steps.

## Git
- Small, focused commits with clear messages, from the main project folder.
- Do not commit `.venv`, `.venv-web` or `best_score.json`.
