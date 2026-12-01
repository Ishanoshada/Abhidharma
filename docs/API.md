# API reference

## Python simulation API

- `simulate_eye_vithi(object_name="visible form", javana="kusala", feeling="upekkha")` — build the standard eye-door teaching sequence.
- `simulate_sense_door_vithi(door="eye", object_name=None, javana="kusala", feeling="upekkha")` — build a process for one of the five sense doors: eye, ear, nose, tongue, or body.
- `simulate_mind_door_vithi(object_name="mental object", javana="kusala", feeling="upekkha")` — build the compact mind-door teaching sequence.
- `simulate_javana(kind="kusala", root="alobha", feeling="upekkha")` — build seven javana teaching moments.
- `classify_kamma(kind="kusala", function="janaka", result_order="garuka", result_time="ditthadhamma")` — return a typed kamma classification record.
- `simulate_kamma_scenario(...)` — return a JSON-friendly kamma scenario dictionary.
- `PLANES` — the 31 planes with Pāli, English, and Singlish labels.
- `simulate_rebirth(destination, expand=False, context_moments=2)` — build a cuti-citta → paṭisandhi-citta → bhavaṅga illustration for a selected plane (1–31); expansion adds 1–10 illustrative bhavaṅga moments on each side.

## Rendering and animation

- `VithiSimulation.to_dict()` — return a JSON-serializable dictionary containing the simulation, moments, and assumptions.
- `render(simulation, language="en", context_lines=None, color=True, theme="ocean")` — return a static English or Singlish terminal frame.
- `play(simulation, speed=1.0, language="en", context_lines=None, color=True, theme="ocean")` — animate one process in the terminal.
- `play_live(factory, duration=None, refresh_ms=16, motion_speed=1.0, language="en", color=True, theme="ocean")` — repeatedly animate samples returned by a factory. The factory returns `(simulation, context_lines)`. Use Ctrl-C to stop, or pass a duration.

Python rendering and animation default to Ocean colors. Pass `color=False` for plain output. Building a simulation object does not start an animation; call `play()` only when you want the terminal animation.

### Serialize without animating

`VithiSimulation.to_dict()` can be printed or saved using the standard-library `json` and `pathlib` modules:

```python
import json
from pathlib import Path

from abhidharma import simulate_eye_vithi

simulation = simulate_eye_vithi(object_name="blue lotus")
data = simulation.to_dict()
json_text = json.dumps(data, ensure_ascii=False, indent=2)

print(json_text)
Path("eye.json").write_text(json_text + "\n", encoding="utf-8")
```

## CLI JSON output

For supported finite commands, `--json` prints structured JSON instead of animation or formatted output. `--output FILE` saves JSON without printing the document; combine both flags to print and save. These flags can appear before or after the command. The continuous `simulate live` command does not support JSON output.

```bash
# Print a simulation model; no animation is played
abhidharma simulate eye --object "blue lotus" --json

# Save a model as UTF-8 JSON
abhidharma simulate eye --object "blue lotus" --output eye.json

# Print and save a rebirth illustration
abhidharma simulate rebirth --to 9 --json --output rebirth.json
```

Supported JSON commands:

- `simulate eye`, `simulate mind`, `simulate profile`, and `simulate rebirth` — simulation data; profile adds display context and rebirth includes its explanation.
- `javan` — simulation data, plus the expanded explanation when `--expand` is set.
- `karma` — the structured kamma scenario (also printed as JSON by default).
- `planes` — an array of 31 plane records.
- `explain TOPIC` — the selected topic and explanation text.
