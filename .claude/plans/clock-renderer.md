# Clock Renderer - Implementation Plan

## Goal
Python CLI app that takes a time input (e.g. `10:35`) and renders a PNG image of a children's learning clock matching the reference photo.

## Clock Design (from reference photo)

The clock is a **children's time-learning clock** with these visual elements:

### Face & Structure
- White circular clock face with a light gray outer ring/bezel
- Center hub (small colored circle where hands meet)

### Hour Numbers (inner ring, large)
Each hour number has a **distinct color**:
| Hour | Color |
|------|-------|
| 12 | dark blue/navy |
| 1 | purple/magenta |
| 2 | green |
| 3 | green |
| 4 | green |
| 5 | orange |
| 6 | orange/red |
| 7 | blue |
| 8 | purple/magenta |
| 9 | green |
| 10 | orange |
| 11 | red |

### Minute Numbers (outer ring, small)
- Numbers 1-60 arranged around the outer edge in small text (dark gray/black)
- Multiples of 5 (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60) are highlighted in color and slightly larger
- Small dot tick marks between minute numbers

### Quadrant Labels (text on the face)
- **"O'clock"** — at the 12 position (left side of 12)
- **"Quarter Past"** — at the 3 position
- **"Half Past"** — at the 6 position
- **"Quarter To"** — at the 9 position

### Clock Hands
- **Hour hand**: Red, shorter, wider, labeled "HOUR" on the hand itself
- **Minute hand**: Dark blue/navy, longer, labeled "MINUTE" on the hand itself
- **Second hand**: Thin green line (we'll skip this — no seconds input)

### Minute Dots
- Small black dots at each minute position around the outer rim

## Tech Stack
- **Python 3.12+** with **PDM** for package management
- **svgwrite** — generate SVG programmatically
- **CairoSVG** — convert SVG to PNG

## Implementation Steps

### 1. Project Setup
- Initialize PDM project (`pdm init`)
- Add dependencies: `svgwrite`, `cairosvg`
- Create `src/lucas_clock/` package structure

### 2. SVG Clock Renderer (`src/lucas_clock/renderer.py`)
Build the clock as an SVG using svgwrite:

1. **Draw bezel** — outer gray circle
2. **Draw face** — white inner circle
3. **Draw minute dots** — 60 small black dots around the rim
4. **Draw minute numbers** — 1-60 in small text, multiples of 5 in color
5. **Draw hour numbers** — 1-12 in large colored text
6. **Draw quadrant labels** — "O'clock", "Quarter Past", "Half Past", "Quarter To"
7. **Draw hour hand** — red, rotated to correct angle, with "HOUR" label
8. **Draw minute hand** — dark blue, rotated to correct angle, with "MINUTE" label
9. **Draw center hub** — small circle at center

### 3. CLI Entry Point (`src/lucas_clock/__main__.py`)
- Parse time argument (format: `HH:MM`)
- Call renderer to produce SVG
- Convert SVG to PNG using CairoSVG
- Save to output file (default: `clock.png`, or user-specified via `-o`)

### 4. File Structure
```
lucas-clock/
├── pyproject.toml
├── src/
│   └── lucas_clock/
│       ├── __init__.py
│       ├── __main__.py      # CLI: parse args, orchestrate
│       └── renderer.py      # SVG generation logic
└── .claude/
    └── plans/
        └── clock-renderer.md
```

## Usage
```bash
pdm run python -m lucas_clock 10:35
pdm run python -m lucas_clock 10:35 -o my_clock.png
```

## Notes
- Hour hand position accounts for minutes (e.g. at 10:30, hour hand is between 10 and 11)
- All angles calculated from 12 o'clock position (top = 0 degrees)
- Image size: 800x800 pixels
