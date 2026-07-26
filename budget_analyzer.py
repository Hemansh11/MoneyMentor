from anthropic import Anthropic

from dashboard import display_dashboard
from history import (
    build_history_summary,
    create_comparison,
    get_previous_week,
    load_history,
    save_week
)
from mentor import start_mentor_chat

import streamlit as st

client = Anthropic(
    api_key=st.secrets["ANTHROPIC_API_KEY"]
)


def get_amount(question, allow_zero=True):
    while True:
        try:
            amount = float(input(question))

            if amount < 0:
                print("Please enter an amount of $0 or more.")
                continue

            if not allow_zero and amount == 0:
                print("Please enter an amount greater than $0.")
                continue

            return amount

        except ValueError:
            print("Please enter numbers only. Example: 50 or 50.25")


def analyze_budget(spent, budget):
    if budget == 0:
        if spent == 0:
            return {
                "percentage_used": 0,
                "amount_remaining": 0,
                "status": "No spending and no budget"
            }

        return {
            "percentage_used": 100,
            "amount_remaining": -spent,
            "status": "Over budget"
        }

    percentage_used = (spent / budget) * 100
    amount_remaining = budget - spent

    if percentage_used > 100:
        status = "Over budget"
    elif percentage_used >= 80:
        status = "Near limit"
    else:
        status = "Within budget"

    return {
        "percentage_used": percentage_used,
        "amount_remaining": amount_remaining,
        "status": status
    }


def ask_yes_or_no(question):
    while True:
        answer = input(question).strip().lower()

        if answer in ["yes", "y"]:
            return True

        if answer in ["no", "n"]:
            return False

        print("Please type yes or no.")


def run_week():
    history = load_history()
    previous_week = get_previous_week(history)

    next_week_number = len(history) + 1

    print("\n========================================")
    print(f"MoneyMentor Week {next_week_number}")
    print("========================================")

    if previous_week:
        current_balance = previous_week.get(
            "projected_total_balance",
            0
        )

        print(
            "Starting balance carried over from "
            f"Week {previous_week.get('week_number', len(history))}: "
            f"${current_balance:.2f}"
        )
    else:
        print("No previous week exists yet.")

        current_balance = get_amount(
            "Enter your current starting balance: $"
        )

    weekly_income = get_amount(
        "Enter your weekly income: $",
        allow_zero=False
    )

    print("\nEnter your actual spending for this week.")

    food = get_amount("Food spending: $")
    transportation = get_amount("Transportation spending: $")
    shopping = get_amount("Shopping spending: $")
    entertainment = get_amount("Entertainment spending: $")
    other = get_amount("Other expenses: $")

    savings = get_amount(
        "Amount placed into savings this week: $"
    )

    print("\nEnter your budget limit for each category.")

    food_budget = get_amount("Food budget: $")
    transportation_budget = get_amount(
        "Transportation budget: $"
    )
    shopping_budget = get_amount("Shopping budget: $")
    entertainment_budget = get_amount(
        "Entertainment budget: $"
    )
    other_budget = get_amount("Other expenses budget: $")

    weekly_expenses = (
        food
        + transportation
        + shopping
        + entertainment
        + other
    )

    total_allocated = weekly_expenses + savings

    remaining_weekly_income = (
        weekly_income - total_allocated
    )

    projected_total_balance = (
        current_balance
        + weekly_income
        - weekly_expenses
    )

    spending = {
        "Food": food,
        "Transportation": transportation,
        "Shopping": shopping,
        "Entertainment": entertainment,
        "Other": other
    }

    budgets = {
        "Food": food_budget,
        "Transportation": transportation_budget,
        "Shopping": shopping_budget,
        "Entertainment": entertainment_budget,
        "Other": other_budget
    }

    budget_results = {}

    for category in spending:
        budget_results[category] = analyze_budget(
            spending[category],
            budgets[category]
        )

    over_budget_categories = []
    near_limit_categories = []
    within_budget_categories = []

    for category, result in budget_results.items():
        if result["status"] == "Over budget":
            over_budget_categories.append(category)

        elif result["status"] == "Near limit":
            near_limit_categories.append(category)

        else:
            within_budget_categories.append(category)

    largest_category = max(spending, key=spending.get)
    largest_amount = spending[largest_category]

    smallest_category = min(spending, key=spending.get)
    smallest_amount = spending[smallest_category]

    overspent_income = weekly_expenses > weekly_income
    overallocated_income = total_allocated > weekly_income

    savings_rate = (savings / weekly_income) * 100

    health_score = 100

    if overspent_income:
        health_score -= 30

    if overallocated_income:
        health_score -= 15

    if savings_rate < 10:
        health_score -= 15
    elif savings_rate < 20:
        health_score -= 5

    health_score -= len(over_budget_categories) * 10

    if len(near_limit_categories) >= 3:
        health_score -= 5

    if health_score < 0:
        health_score = 0

    current_week = {
        "weekly_income": weekly_income,
        "current_balance": current_balance,
        "weekly_expenses": weekly_expenses,
        "savings": savings,
        "total_allocated": total_allocated,
        "remaining_weekly_income": remaining_weekly_income,
        "projected_total_balance": projected_total_balance,
        "spending": spending,
        "budgets": budgets,
        "budget_results": budget_results,
        "savings_rate": savings_rate,
        "largest_category": largest_category,
        "largest_amount": largest_amount,
        "smallest_category": smallest_category,
        "smallest_amount": smallest_amount,
        "health_score": health_score,
        "overspent_income": overspent_income,
        "overallocated_income": overallocated_income,
        "over_budget_categories": over_budget_categories,
        "near_limit_categories": near_limit_categories,
        "within_budget_categories": within_budget_categories
    }

    comparison = create_comparison(
        current_week,
        previous_week
    )

    display_dashboard(
        weekly_income=weekly_income,
        current_balance=current_balance,
        weekly_expenses=weekly_expenses,
        savings=savings,
        remaining_weekly_income=remaining_weekly_income,
        projected_total_balance=projected_total_balance,
        spending=spending,
        budgets=budgets,
        budget_results=budget_results,
        savings_rate=savings_rate,
        largest_category=largest_category,
        largest_amount=largest_amount,
        health_score=health_score,
        overspent_income=overspent_income,
        over_budget_categories=over_budget_categories,
        near_limit_categories=near_limit_categories,
        history_count=len(history),
        comparison=comparison
    )

    category_summary = ""

    for category in spending:
        category_summary += f"""
{category}:
Spent: ${spending[category]:.2f}
Budget: ${budgets[category]:.2f}
Budget used: {budget_results[category]["percentage_used"]:.1f}%
Status: {budget_results[category]["status"]}
"""

    if comparison is None:
        comparison_summary = (
            "There is no previous week available."
        )
    else:
        comparison_summary = f"""
Compared with Week {comparison["previous_week_number"]}:

Expense change:
${comparison["expense_change"]:.2f}

Savings change:
${comparison["savings_change"]:.2f}

Projected balance change:
${comparison["balance_change"]:.2f}

Savings rate change:
{comparison["savings_rate_change"]:.1f} percentage points

Health score change:
{comparison["health_score_change"]:.1f} points

Category spending changes:
{comparison["spending_changes"]}
"""

    history_summary = build_history_summary(history)

    prompt = f"""
You are MoneyMentor, an AI financial mentor for teenagers ages 13 to 19.

CURRENT WEEK

Week number:
{next_week_number}

Weekly income:
${weekly_income:.2f}

Starting balance:
${current_balance:.2f}

Weekly expenses:
${weekly_expenses:.2f}

Savings contribution:
${savings:.2f}

Remaining weekly income:
${remaining_weekly_income:.2f}

Projected total balance:
${projected_total_balance:.2f}

Largest spending category:
{largest_category} at ${largest_amount:.2f}

Savings rate:
{savings_rate:.1f}%

Health score:
{health_score}/100

Over-budget categories:
{", ".join(over_budget_categories) if over_budget_categories else "None"}

Near-limit categories:
{", ".join(near_limit_categories) if near_limit_categories else "None"}

CATEGORY DETAILS

{category_summary}

WEEK-TO-WEEK COMPARISON

{comparison_summary}

PREVIOUS WEEKLY HISTORY

{history_summary}

Instructions:

The starting balance was carried over from the previous week unless this is Week 1.

Do not call the starting balance unaccounted income.

Do not treat the starting balance as weekly income.

Savings contributions are not expenses.

Use exact dollar amounts.

Clearly distinguish the current week from previous weeks.

Do not invent history.

Provide:

1. A short current-week summary.
2. The strongest financial habit.
3. The biggest current concern.
4. A comparison with the previous week.
5. The most important category trend.
6. An evaluation of savings progress.
7. One focused goal for next week.
8. Three realistic actions.

Keep the response clear, practical, and appropriate for a high school student.
"""

    try:
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1000,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        print("\n===== MoneyMentor Multi-Week Report =====\n")
        print(message.content[0].text)

    except Exception as error:
        print("\nMoneyMentor could not generate the report.")
        print("Error:", error)

    saved_record = save_week(current_week)

    if saved_record:
        print(
            f"\nWeek {saved_record['week_number']} "
            "was saved successfully."
        )

    updated_history = load_history()

    updated_history_summary = build_history_summary(
        updated_history
    )

    start_mentor_chat(
        client=client,
        weekly_income=weekly_income,
        current_balance=current_balance,
        weekly_expenses=weekly_expenses,
        savings=savings,
        total_allocated=total_allocated,
        remaining_weekly_income=remaining_weekly_income,
        projected_total_balance=projected_total_balance,
        spending=spending,
        budgets=budgets,
        budget_results=budget_results,
        savings_rate=savings_rate,
        largest_category=largest_category,
        largest_amount=largest_amount,
        health_score=health_score,
        overspent_income=overspent_income,
        overallocated_income=overallocated_income,
        over_budget_categories=over_budget_categories,
        near_limit_categories=near_limit_categories,
        history_summary=updated_history_summary,
        comparison=comparison
    )


print("========================================")
print("Welcome to MoneyMentor")
print("Multi-Week Teen Budget Analyzer")
print("========================================")

while True:
    run_week()

    enter_another_week = ask_yes_or_no(
        "\nWould you like to enter another week? yes/no: "
    )

    if not enter_another_week:
        break

print("\nThank you for using MoneyMentor.")