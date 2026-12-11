# Blue Wizard's Cozy Run
#### Video Demo: <URL HERE>

#### Description:
**Blue Wizard's Cozy Run** is an atmospheric 2D endless runner built with Python and `pygame-ce`. You play as a Blue Wizard dashing through a twilight mossy cavern filled with drifting fireflies, hanging ferns, and animated green and orange slimes. Survive as long as possible by timing single and double jumps, dodging both ground and aerial slimes, and setting new personal survival records.

### Features
- **Blue Wizard Player**: Custom-cropped and scaled sprite animations for idle, walking, jumping, and mid-air double-jump dash effects.
- **Layered Cozy Environment**: Gradient twilight cave sky, drifting glowing fireflies, parallax mossy hills, hanging vegetation, and a seamlessly scrolling mossy-grass and cave-stone floor.
- **Time-Based Scoring & Difficulty Scaling**: Survival score counts in whole seconds (pausing cleanly when the game is paused), while scroll speed and obstacle spawn pacing gradually increase over time.
- **Persistent High Score**: Automatically saves and loads your best survival time in `highscore.json`.
- **Responsive Controls & Audio**:
  - `SPACE` / `W` / `Up Arrow` / Mouse Click: Jump (supports double jump in mid-air)
  - `S` / `Down Arrow`: Fast-fall while airborne
  - `P` / `Esc`: Pause / Resume
  - `M`: Mute / Unmute audio (background music also softens automatically on death or pause)

### Project Structure
- `project.py`: Main CS50P game module containing `main()`, game loop states (`title`, `playing`, `paused`, `game_over`), asset builders, physics, collision detection, scoring, and high-score persistence helpers.
- `main.py`: Thin launcher entry point calling `project.main()`.
- `test_project.py`: `pytest` unit test suite covering `calculate_score`, `calculate_speed`, `spawn_interval_ms`, `obstacle_movement`, `collisions`, `update_player_physics`, and high-score persistence.
- `requirements.txt`: Python package dependencies.
- `graphics/`, `audio/`, `font/`: Sprite sheets, animation frames, sound effects, background music, and pixel font (`Pixeltype.ttf`).

### How to Run
```bash
pip install -r requirements.txt
python project.py
```

### How to Run Tests
```bash
pytest
```
