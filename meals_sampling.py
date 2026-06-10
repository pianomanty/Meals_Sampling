from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np


BASE_DIR = Path(__file__).resolve().parent
MASTER_LIST_PATH = BASE_DIR / "meals_master_list.txt"
MEMORY_CSV_PATH = BASE_DIR / "meals_memory.csv"
SCREEN_WIDTH = 72


@dataclass
class MealRecord:
	meal: str
	successes: int = 0
	failures: int = 0


def clear_screen() -> None:
	if not sys.stdout.isatty():
		return
	print("\033[2J\033[H", end="")


def draw_rule(char: str = "=") -> None:
	print(char * SCREEN_WIDTH)


def truncate(text: str, limit: int) -> str:
	if len(text) <= limit:
		return text
	return text[: max(0, limit - 3)] + "..."


def summarize_recent_draws(session_draws: list[str], limit: int = 5) -> str:
	if not session_draws:
		return "None yet"
	recent_draws = session_draws[-limit:]
	summary = ", ".join(recent_draws)
	if len(session_draws) > limit:
		return f"{summary} (+{len(session_draws) - limit} more)"
	return summary


def render_dashboard(session_draws: list[str], accepted_count: int, passed_count: int, remaining: int) -> None:
	clear_screen()
	draw_rule()
	print("MEAL PLANNER".center(SCREEN_WIDTH))
	draw_rule()
	print(f"Remaining meals: {remaining}")
	print(f"Draws this session: {len(session_draws)}")
	print(f"Accepted this session: {accepted_count}")
	print(f"Passed this session: {passed_count}")
	print(f"Recent draws: {summarize_recent_draws(session_draws)}")
	draw_rule("-")


def print_suggestion(meal: str) -> None:
	print(f"Meal Suggestion: {truncate(meal, SCREEN_WIDTH - 17)}")
	print("Enter 1 to accept, or 0 to pass.")


def print_final_summary(session_draws: list[str], accepted_count: int, passed_count: int) -> None:
	draw_rule()
	print("NO MORE SUGGESTIONS".center(SCREEN_WIDTH))
	draw_rule()
	print(f"Draws shown: {len(session_draws)}")
	print(f"Accepted: {accepted_count}")
	print(f"Passed: {passed_count}")
	print(f"Session order: {summarize_recent_draws(session_draws, limit=len(session_draws))}")


def load_master_meals(path: Path) -> list[str]:
	if not path.exists():
		raise FileNotFoundError(f"Master list not found: {path}")

	seen: set[str] = set()
	meals: list[str] = []
	with path.open(newline="", encoding="utf-8") as file_handle:
		for line in file_handle:
			meal = line.strip()
			if not meal or meal in seen:
				continue
			seen.add(meal)
			meals.append(meal)
	return meals


def load_memory(path: Path) -> dict[str, MealRecord]:
	if not path.exists():
		return {}

	memory: dict[str, MealRecord] = {}
	with path.open(newline="", encoding="utf-8") as file_handle:
		reader = csv.DictReader(file_handle)
		for row in reader:
			meal = (row.get("meal") or "").strip()
			if not meal or meal in memory:
				continue

			successes = int(row.get("successes") or 0)
			failures = int(row.get("failures") or 0)
			memory[meal] = MealRecord(meal=meal, successes=successes, failures=failures)

	return memory


def save_memory(path: Path, memory: Iterable[MealRecord]) -> None:
	with path.open("w", newline="", encoding="utf-8") as file_handle:
		writer = csv.DictWriter(file_handle, fieldnames=["meal", "successes", "failures"])
		writer.writeheader()
		for record in memory:
			writer.writerow(
				{
					"meal": record.meal,
					"successes": record.successes,
					"failures": record.failures,
				}
			)


def sync_memory(master_meals: list[str], memory_path: Path) -> dict[str, MealRecord]:
	memory = load_memory(memory_path)
	updated = False

	for meal in master_meals:
		if meal in memory:
			continue
		memory[meal] = MealRecord(meal=meal)
		updated = True

	if updated or not memory_path.exists():
		save_memory(memory_path, memory.values())

	return memory


def sample_meal(memory: dict[str, MealRecord], unseen_meals: set[str]) -> str:
	candidates = [memory[meal] for meal in unseen_meals]
	if not candidates:
		raise ValueError("no more suggestions")

	samples = [np.random.beta(record.successes + 1, record.failures + 1) for record in candidates]
	best_index = int(np.argmax(samples))
	return candidates[best_index].meal


def prompt_for_result(meal: str, session_draws: list[str], accepted_count: int, passed_count: int, remaining: int) -> int:
	render_dashboard(session_draws, accepted_count, passed_count, remaining)
	print_suggestion(meal)
	while True:
		user_input = input("Enter 0 to pass, or 1 to accept\nInput: ").strip()
		if user_input in {"0", "1"}:
			return int(user_input)
		print("Please enter 0 or 1.")


def main() -> None:
	master_meals = load_master_meals(MASTER_LIST_PATH)
	memory = sync_memory(master_meals, MEMORY_CSV_PATH)

	if not master_meals:
		print("No more suggestions")
		return

	unseen_meals = set(master_meals)
	session_draws: list[str] = []
	accepted_count = 0
	passed_count = 0

	while unseen_meals:
		meal = sample_meal(memory, unseen_meals)
		session_draws.append(meal)
		unseen_meals.remove(meal)

		result = prompt_for_result(meal, session_draws, accepted_count, passed_count, len(unseen_meals))
		record = memory[meal]
		if result == 1:
			record.successes += 1
			accepted_count += 1
		else:
			record.failures += 1
			passed_count += 1

		save_memory(MEMORY_CSV_PATH, memory.values())

	clear_screen()
	print_final_summary(session_draws, accepted_count, passed_count)


if __name__ == "__main__":
	main()
