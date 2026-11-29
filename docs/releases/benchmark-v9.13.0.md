# benchmark-v9.13.0

Full managed benchmark runs now include GiraffeBench. Each model produces
a realistic walking giraffe as a single Three.js HTML file in one response.
The runner captures a PNG and an animated GIF for each trial and reports
whether the scene rendered and moved. Use the animation to judge appearance
and gait.

GiraffeBench runs low, medium, and high effort where the model exposes
those controls. Models with fewer supported levels run the available levels.
The report links each trial's visuals and records generation time and any
backend-reported reasoning-token count. Run
`uv run --locked playwright install chromium --only-shell` after syncing
the environment to install the renderer.

The active roster now follows Mei's model cards: Groot, base Qwen3.6,
Ornith 1.5, and Inkling 2 Mini. Logics-SWE remains available as a historical
reference, with its earlier scores and profiles preserved.
