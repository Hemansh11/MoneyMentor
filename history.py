import json
import os
from datetime import datetime


HISTORY_FILE = os.path.join(
    os.path.dirname(__file__),
    "data",
    "weekly_history.json"
)


def ensure_history_file():
    data_folder = os.path.dirname(HISTORY_FILE)

    if not os.path.exists(data_folder):
        os.makedirs(data_folder)

    if not os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)


def load_history():
    ensure_history_file()

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        if not isinstance(history, list):
            return []

        return history

    except json.JSONDecodeError:
        print(
            "Warning: The history file could not be read. "
            "A new history list will be used."
        )
        return []

    except OSError as error:
        print("History could not be loaded.")
        print("Error:", error)
        return []


def save_week(week_record):
    history = load_history()

    week_record["week_number"] = len(history) + 1
    week_record["saved_at"] = datetime.now().isoformat(
        timespec="seconds"
    )

    history.append(week_record)

    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(history, file, indent=4)

        return week_record

    except OSError as error:
        print("The weekly record could not be saved.")
        print("Error:", error)
        return None


def get_previous_week(history):
    if not history:
        return None

    return history[-1]


def calculate_change(current_value, previous_value):
    return current_value - previous_value


def create_comparison(current_week, previous_week):
    if previous_week is None:
        return None

    spending_changes = {}

    current_spending = current_week.get("spending", {})
    previous_spending = previous_week.get("spending", {})

    all_categories = set(current_spending) | set(previous_spending)

    for category in all_categories:
        current_amount = current_spending.get(category, 0)
        previous_amount = previous_spending.get(category, 0)

        spending_changes[category] = calculate_change(
            current_amount,
            previous_amount
        )

    return {
        "previous_week_number": previous_week.get(
            "week_number",
            "Previous"
        ),
        "expense_change": calculate_change(
            current_week["weekly_expenses"],
            previous_week.get("weekly_expenses", 0)
        ),
        "savings_change": calculate_change(
            current_week["savings"],
            previous_week.get("savings", 0)
        ),
        "balance_change": calculate_change(
            current_week["projected_total_balance"],
            previous_week.get("projected_total_balance", 0)
        ),
        "health_score_change": calculate_change(
            current_week["health_score"],
            previous_week.get("health_score", 0)
        ),
        "savings_rate_change": calculate_change(
            current_week["savings_rate"],
            previous_week.get("savings_rate", 0)
        ),
        "spending_changes": spending_changes
    }


def format_money_change(change):
    if change > 0:
        return f"up ${change:.2f}"

    if change < 0:
        return f"down ${abs(change):.2f}"

    return "no change"


def format_number_change(change, unit=""):
    if change > 0:
        return f"up {change:.1f}{unit}"

    if change < 0:
        return f"down {abs(change):.1f}{unit}"

    return "no change"


def build_history_summary(history, maximum_weeks=4):
    if not history:
        return "No previous weekly records exist."

    selected_history = history[-maximum_weeks:]
    summary_parts = []

    for week in selected_history:
        week_number = week.get("week_number", "Unknown")

        summary_parts.append(
            f"""
Week {week_number}:
Weekly income: ${week.get("weekly_income", 0):.2f}
Weekly expenses: ${week.get("weekly_expenses", 0):.2f}
Savings contribution: ${week.get("savings", 0):.2f}
Projected balance: ${week.get("projected_total_balance", 0):.2f}
Savings rate: {week.get("savings_rate", 0):.1f}%
Health score: {week.get("health_score", 0)}/100
Largest spending category: {week.get("largest_category", "Unknown")}
Over-budget categories: {
    ", ".join(week.get("over_budget_categories", []))
    if week.get("over_budget_categories")
    else "None"
}
"""
        )

    return "\n".join(summary_parts)