# Architecture

`src/pongclone/` is split into a **pure core**, which holds every game rule and can be tested
without a display, and a **thin shell**, which draws, plays sounds and reads keys.

| Module | Layer | Owns |
| --- | --- | --- |
| `config` | core | Court geometry and tuning constants. Every number the specs name lives here. |
| `model` | core | `Ball`, `Paddle`, `Side`, `Settings`, the modes, paddle movement limits and swing strength. |
| `physics` | core | One frame of ball motion, wall bounces, speed limits, paddle hits, contact angle and anti-tunnelling. |
| `ai` | core | The Simple and Predictive strategies, and the exact intercept prediction. |
| `game` | core | `Game`: match state, `tick()`, player commands and AI timing. It returns `Event`s instead of causing side effects. |
| `render` | shell | The turtle window, court, HUD and start-up dialogs. It only reads `Game`. |
| `audio` | shell | Plays `Event` sounds in the background with `afplay` or `mpg123`. |
| `app` | shell | Key bindings and the main loop. The `pongclone` console script runs `main()`. |

## Invariants

- The core never imports `turtle`, `subprocess` or `platform`. Tests import only the core and `audio`.
- Game state changes only through `Game`'s methods: `tick`, `move`, `change_strength`, `toggle_pause` and `quit`.
- The shell reacts to `Event`s. A new sound or HUD update means a new `Event`, not a callback inside the core.
- There's no frame-rate cap. Speed depends on the host machine, as `openspec/specs/ball-physics` says.
- Behaviour changes go through an OpenSpec change (`openspec/changes/`) before the code changes.
