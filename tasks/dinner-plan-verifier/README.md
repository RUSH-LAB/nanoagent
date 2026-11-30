# Dinner at Six

Choose a menu, kitchen and serving time. NanoAgent's agent submits a kitchen
schedule and a deterministic verifier checks its feasibility and latest start.

## Tools

`inspect_dinner` returns the selected recipes, equipment and planning window.
`plan-dinner` gives the agent the puzzle rules in its prompt and verifies its submitted schedule.
The inspection tool exposes the puzzle rules. The agent computes the schedule.

## Layout

The recipes and equipment in `ui/presets.js` are puzzle fixtures. Serving
times are minutes after midnight, and planning begins up to 120 minutes
before serving. Oven transitions end at the next bake's start. The verifier
enumerates equipment assignments and activity orders, then solves the timing
constraints for each order to establish the exact optimum.

## Develop and run

Run the verifier tests from this directory with `uv sync --extra dev` and
`uv run --frozen pytest`.

To exercise the MCP tool and all eight task combinations, run the same test
suite with the NanoAgent project's Python environment. The setup form uses
the NanoAgent page kit's named `setup` export.
