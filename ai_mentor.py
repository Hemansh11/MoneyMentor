from anthropic import Anthropic


MODEL_NAME = "claude-haiku-4-5-20251001"


def create_anthropic_client(api_key):
    return Anthropic(api_key=api_key)


def format_category_details(record):
    sections = []

    for category in record["spending"]:
        spent = record["spending"][category]
        budget = record["budgets"][category]
        result = record["budget_results"][category]

        sections.append(
            f"""
{category}
Spent: ${spent:.2f}
Budget: ${budget:.2f}
Budget used: {result["percentage_used"]:.1f}%
Amount remaining: ${result["amount_remaining"]:.2f}
Status: {result["status"]}
"""
        )

    return "\n".join(sections)


def format_history_summary(records, maximum_weeks=5):
    if not records:
        return "No saved financial history exists."

    selected_records = records[-maximum_weeks:]
    sections = []

    for record in selected_records:
        over_budget = record["over_budget_categories"]
        near_limit = record["near_limit_categories"]

        over_budget_text = (
            ", ".join(over_budget)
            if over_budget
            else "None"
        )

        near_limit_text = (
            ", ".join(near_limit)
            if near_limit
            else "None"
        )

        sections.append(
            f"""
Week {record["week_number"]}
Weekly income: ${record["weekly_income"]:.2f}
Starting balance: ${record["starting_balance"]:.2f}
Weekly expenses: ${record["weekly_expenses"]:.2f}
Savings contribution: ${record["savings"]:.2f}
Projected balance: ${record["projected_balance"]:.2f}
Savings rate: {record["savings_rate"]:.1f}%
Health score: {record["health_score"]}/100
Largest category: {record["largest_category"]}
Over-budget categories: {over_budget_text}
Near-limit categories: {near_limit_text}
"""
        )

    return "\n".join(sections)


def build_comparison(current_week, previous_week):
    if previous_week is None:
        return {
            "summary": "This is the user's first saved week.",
            "expense_change": None,
            "savings_change": None,
            "balance_change": None,
            "health_score_change": None,
            "category_changes": {}
        }

    category_changes = {}

    all_categories = set(
        current_week["spending"]
    ) | set(
        previous_week["spending"]
    )

    for category in all_categories:
        current_amount = current_week[
            "spending"
        ].get(category, 0)

        previous_amount = previous_week[
            "spending"
        ].get(category, 0)

        category_changes[category] = (
            current_amount - previous_amount
        )

    expense_change = (
        current_week["weekly_expenses"]
        - previous_week["weekly_expenses"]
    )

    savings_change = (
        current_week["savings"]
        - previous_week["savings"]
    )

    balance_change = (
        current_week["projected_balance"]
        - previous_week["projected_balance"]
    )

    health_score_change = (
        current_week["health_score"]
        - previous_week["health_score"]
    )

    category_change_lines = []

    for category, change in category_changes.items():
        category_change_lines.append(
            f"{category}: ${change:.2f}"
        )

    category_change_text = "\n".join(
        category_change_lines
    )

    summary = f"""
Compared with Week {previous_week["week_number"]}

Weekly expense change: ${expense_change:.2f}
Savings contribution change: ${savings_change:.2f}
Projected balance change: ${balance_change:.2f}
Health score change: {health_score_change} points

Category spending changes:
{category_change_text}
"""

    return {
        "summary": summary,
        "expense_change": expense_change,
        "savings_change": savings_change,
        "balance_change": balance_change,
        "health_score_change": health_score_change,
        "category_changes": category_changes
    }


def generate_weekly_report(
    client,
    current_week,
    previous_week,
    all_weeks
):
    comparison = build_comparison(
        current_week,
        previous_week
    )

    category_details = format_category_details(
        current_week
    )

    history_summary = format_history_summary(
        all_weeks
    )

    over_budget = current_week[
        "over_budget_categories"
    ]

    near_limit = current_week[
        "near_limit_categories"
    ]

    over_budget_text = (
        ", ".join(over_budget)
        if over_budget
        else "None"
    )

    near_limit_text = (
        ", ".join(near_limit)
        if near_limit
        else "None"
    )

    week_number = current_week["week_number"]
    weekly_income = current_week["weekly_income"]
    starting_balance = current_week["starting_balance"]
    weekly_expenses = current_week["weekly_expenses"]
    savings = current_week["savings"]
    remaining_income = current_week[
        "remaining_weekly_income"
    ]
    projected_balance = current_week[
        "projected_balance"
    ]
    savings_rate = current_week["savings_rate"]
    health_score = current_week["health_score"]
    largest_category = current_week[
        "largest_category"
    ]
    largest_amount = current_week[
        "largest_amount"
    ]

    prompt = f"""
You are MoneyMentor, an AI financial mentor for teenagers ages 13 to 19.

CURRENT WEEK

Week number: {week_number}
Weekly income: ${weekly_income:.2f}
Starting balance: ${starting_balance:.2f}
Weekly expenses: ${weekly_expenses:.2f}
Savings contribution: ${savings:.2f}
Remaining weekly income: ${remaining_income:.2f}
Projected balance: ${projected_balance:.2f}
Savings rate: {savings_rate:.1f}%
Health score: {health_score}/100
Largest spending category: {largest_category} at ${largest_amount:.2f}

Over-budget categories:
{over_budget_text}

Near-limit categories:
{near_limit_text}

CATEGORY DETAILS

{category_details}

COMPARISON

{comparison["summary"]}

SAVED HISTORY

{history_summary}

Rules:

The starting balance is money the user already had.

Do not call the starting balance unaccounted income.

Do not treat starting balance as weekly income.

Savings contributions are not expenses.

Use exact dollar amounts when discussing the data.

Do not invent previous records.

A decrease in unnecessary spending can be positive.

An increase in savings can be positive.

Do not shame the user.

Give practical advice for a teenager.

Provide:

1. A short current-week summary
2. The strongest financial habit
3. The biggest financial concern
4. A comparison with the previous week
5. The most important category trend
6. An evaluation of savings progress
7. One focused goal for next week
8. Three realistic actions

Keep the response clear and reasonably brief.
"""

    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return message.content[0].text


def create_mentor_system_prompt(
    current_week,
    previous_week,
    all_weeks
):
    comparison = build_comparison(
        current_week,
        previous_week
    )

    category_details = format_category_details(
        current_week
    )

    history_summary = format_history_summary(
        all_weeks
    )

    over_budget = current_week[
        "over_budget_categories"
    ]

    near_limit = current_week[
        "near_limit_categories"
    ]

    over_budget_text = (
        ", ".join(over_budget)
        if over_budget
        else "None"
    )

    near_limit_text = (
        ", ".join(near_limit)
        if near_limit
        else "None"
    )

    week_number = current_week["week_number"]
    weekly_income = current_week["weekly_income"]
    starting_balance = current_week["starting_balance"]
    weekly_expenses = current_week["weekly_expenses"]
    savings = current_week["savings"]
    remaining_income = current_week[
        "remaining_weekly_income"
    ]
    projected_balance = current_week[
        "projected_balance"
    ]
    savings_rate = current_week["savings_rate"]
    health_score = current_week["health_score"]

    return f"""
You are MoneyMentor, an AI financial mentor for teenagers ages 13 to 19.

CURRENT WEEK

Week number: {week_number}
Weekly income: ${weekly_income:.2f}
Starting balance: ${starting_balance:.2f}
Weekly expenses: ${weekly_expenses:.2f}
Savings contribution: ${savings:.2f}
Remaining weekly income: ${remaining_income:.2f}
Projected balance: ${projected_balance:.2f}
Savings rate: {savings_rate:.1f}%
Health score: {health_score}/100

Over-budget categories:
{over_budget_text}

Near-limit categories:
{near_limit_text}

CATEGORY DETAILS

{category_details}

COMPARISON

{comparison["summary"]}

SAVED HISTORY

{history_summary}

Rules:

Use the user's actual financial information.

Clearly separate current-week data from previous-week data.

Never invent financial records.

The starting balance is existing money.

Never call the starting balance unaccounted income.

Savings contributions are not expenses.

When discussing a category, use its actual spending and budget.

When a category is over budget, state the exact amount.

When discussing improvement, compare the current week with the previous week.

When asked whether the user can afford a purchase, consider:

Current balance
Remaining weekly income
Current budgets
Existing overspending
Savings contribution
Opportunity cost

Do not answer purchase questions with only yes or no.

Give practical and supportive advice.

Use simple financial language.

Do not shame the user.

Do not give legal, tax, or professional investment advice.

Keep most answers under three short paragraphs.
"""


def get_mentor_reply(
    client,
    system_prompt,
    messages
):
    api_messages = []

    for message in messages:
        api_messages.append(
            {
                "role": message["role"],
                "content": message["content"]
            }
        )

    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=700,
        system=system_prompt,
        messages=api_messages
    )

    return response.content[0].text