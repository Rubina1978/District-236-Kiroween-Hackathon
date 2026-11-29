import json
import os
from settings import RUNNING_ON_WEB

# Where the best score is kept.
# On the computer: a small file in the Game folder.
# On the website: the browser's own storage (localStorage), under this name.
BEST_SCORE_FILE = "best_score.json"
BEST_SCORE_KEY = "district236_best"


class Score:
    def __init__(self):
        self.points = 0

    def give_points(self, points, multiplier):
        self.points += (points * multiplier)

    def return_points(self):
        return self.points

    def reset_points(self):
        self.points = 0


def load_best_score():
    """Return the saved best score, or 0 if nothing has been saved yet."""
    if RUNNING_ON_WEB:
        # js only exists in the browser, so it is imported here, not at the top.
        import js
        saved = js.localStorage.getItem(BEST_SCORE_KEY)
        # When nothing is saved yet the browser returns "null". Depending on the
        # Pyodide version that arrives as None or as a special JsNull object, so
        # check for real text instead of checking for None.
        if not isinstance(saved, str):
            return 0
        try:
            return int(saved)
        except (ValueError, TypeError):
            return 0

    # On the computer: the first time anyone plays, the file does not exist yet.
    if not os.path.exists(BEST_SCORE_FILE):
        return 0
    try:
        with open(BEST_SCORE_FILE, "r") as f:
            data = json.load(f)
        return int(data["best"])
    except (OSError, ValueError, KeyError, TypeError):
        # A broken or empty file must not crash the game.
        return 0


def save_best_score(points):
    """Save `points` as the best score."""
    if RUNNING_ON_WEB:
        import js
        # localStorage only stores text, so the number is turned into a string.
        js.localStorage.setItem(BEST_SCORE_KEY, str(points))
        return

    try:
        with open(BEST_SCORE_FILE, "w") as f:
            json.dump({"best": points}, f)
    except OSError:
        # If the file cannot be written, the game simply carries on.
        pass
