# Fluid Simulation
# Fluid Sim

A little fluid toy made with Python and pygame. Drag the mouse around and watch the colors swirl.

No NumPy, just plain lists. That's why the grid is small (48x36): it has to keep up in a browser.

## Controls

- Left drag: paint and push the fluid
- Right drag: push without adding color
- Space: pause
- C: clear

## Run it

    pip install pygame-ce
    python main.py

Run that from inside the `fluidsim` folder.

## Build for the web

From the folder above `fluidsim`:

    pip install pygbag
    python -m pygbag --archive fluidsim

This makes `fluidsim/build/web.zip`, which you can upload to itch.io as an HTML game.

## Tweaking

The settings are at the top of `main.py`.

- `VORTICITY`: higher means more little swirls
- `DYE_FADE`: closer to 1 means colors stick around longer
- `RADIUS`: brush size
- `ITERATIONS`: higher is more accurate but slower
- `W`, `H`, `SCALE`: grid and window size

## Credit

Based on Jos Stam's "Stable Fluids" method.
