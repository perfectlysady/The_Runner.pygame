# The Runner

#### Video Demo: https://youtu.be/sulo2oKsU8A

## Description

**The Runner** is a 2D endless runner game built with Python and Pygame for CS50’s Introduction to Programming with Python. The player controls a runner navigating an obstacle course while avoiding incoming hazards and aiming to survive as long as possible to beat their saved high score.

### How the Game Works
When the game starts, the player is placed on a side-scrolling ground plane with animated movement and jumping physics. Obstacles appear over time and move toward the player, requiring well-timed jumps or input actions to avoid collisions. Score increases as the run progresses, and the game tracks the player’s highest achieved score across sessions so they can try to top their previous best. If the player collides with an obstacle, the game transitions to a game-over/retry state where they can restart cleanly without leftover obstacle state or broken timers.

### Project Structure & Files
* **`project.py`**: Contains the `main()` game loop and Pygame initialization alongside top-level helper functions responsible for core game logic—such as score calculation, obstacle updates, collision checks, and high-score loading/saving. Keeping game logic separated into standalone functions makes the code cleaner to maintain and straightforward to unit test.
* **`test_project.py`**: Contains `pytest` unit tests (`test_*`) that verify the behavior and edge cases of the helper functions in `project.py` without requiring a live display window.
* **`requirements.txt`**: Lists `pygame` so dependencies can be installed easily in a fresh environment.
* **`graphics/`, `audio/`, and `font/`**: Hold the visual sprites/backgrounds, sound effects/music, and pixel/custom typography used to render the game world and interface.
* **`highscore.json`**: Stores the persistent high score in JSON format so progress is preserved between runs.

### Design Choices
A major design choice in refactoring the game for CS50P was isolating pure and state-handling logic into top-level functions rather than keeping everything inside a single monolithic loop or global variables. In Pygame projects, importing a module that immediately opens a window or starts an infinite loop can cause issues during automated testing, so wrapping execution inside `main()` under `if __name__ == "__main__":` keeps imports safe and predictable. Storing high scores in JSON gives a lightweight, human-readable save format with safe fallback handling if the file is missing or malformed.

## How to Run & Test

Install dependencies:

```bash
pip install -r requirements.txt
