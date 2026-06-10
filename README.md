# Meals Sampling

This project is a terminal-based meal planner that uses Thompson sampling to suggest meals from a master list.

## What It Does

- Reads meal names from `meals_master_list.txt`, with one meal per line.
- Creates or updates `meals_memory.csv` so every meal has `successes` and `failures` counters.
- Suggests a meal using Thompson sampling from the stored counters.
- Prompts for `1` to accept or `0` to pass.
- Skips meals already shown during the current session.
- Stops with `No more suggestions` after every meal in the master list has been shown once.

## Files

- `meals_sampling.py`: the CLI app.
- `meals_master_list.txt`: the source list of meals.
- `meals_memory.csv`: the generated memory file used for Thompson sampling.

## Setup

The project uses Python 3.13 and the included virtual environment.

If you want to run it manually from the repo root:

```bash
.venv/bin/python meals_sampling.py
```

## Master List Format

Put one meal per line in `meals_master_list.txt`:

```text
Tacos
Pasta
Soup
Chicken Stir Fry
```

Empty lines are ignored. Duplicate meal names are ignored when the master list is loaded.

## Memory File Format

`meals_memory.csv` is created automatically if it does not exist. It uses these columns:

- `meal`
- `successes`
- `failures`

Each new meal starts with `0` for both counters.

## Running The App

1. Add meal names to `meals_master_list.txt`.
2. Run `python meals_sampling.py` or `.venv/bin/python meals_sampling.py`.
3. For each suggestion, enter `1` to accept or `0` to pass.

The screen refreshes between draws and shows the current session totals, recent draws, and the remaining number of unseen meals.

## Notes

- The current implementation keeps session-level draw history so the same meal is not shown twice in one run.
- If the master list is empty, the app prints `No more suggestions` and exits.
