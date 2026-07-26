def start_mentor_chat(
    client,
    weekly_income,
    current_balance,
    weekly_expenses,
    savings,
    total_allocated,
    remaining_weekly_income,
    projected_total_balance,
    spending,
    budgets,
    budget_results,
    savings_rate,
    largest_category,
    largest_amount,
    health_score,
    overspent_income,
    overallocated_income,
    over_budget_categories,
    near_limit_categories,
    history_summary,
    comparison
):
    category_summary = ""

    for category in spending:
        amount_remaining = budget_results[
            category
        ]["amount_remaining"]

        if amount_remaining >= 0:
            budget_difference = (
                f"${amount_remaining:.2f} remaining"
            )
        else:
            budget_difference = (
                f"${abs(amount_remaining):.2f} over budget"
            )

        category_summary += f"""
{category}:
Actual spending: ${spending[category]:.2f}
Budget limit: ${budgets[category]:.2f}
Budget used: {budget_results[category]["percentage_used"]:.1f}%
Status: {budget_results[category]["status"]}
Budget difference: {budget_difference}
"""

    if comparison is None:
        comparison_summary = (
            "There is no earlier week available for comparison."
        )
    else:
        comparison_summary = f"""
Compared with Week {comparison["previous_week_number"]}:

Weekly expense change:
${comparison["expense_change"]:.2f}

Savings contribution change:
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

    financial_summary = f"""
CURRENT WEEK

Weekly income:
${weekly_income:.2f}

Starting balance:
${current_balance:.2f}

Total weekly expenses:
${weekly_expenses:.2f}

Weekly savings contribution:
${savings:.2f}

Total income allocated:
${total_allocated:.2f}

Remaining weekly income:
${remaining_weekly_income:.2f}

Projected total balance:
${projected_total_balance:.2f}

Largest spending category:
{largest_category} at ${largest_amount:.2f}

Savings rate:
{savings_rate:.1f}%

Financial health score:
{health_score}/100

Expenses exceeded weekly income:
{overspent_income}

Expenses and savings exceeded weekly income:
{overallocated_income}

Categories over budget:
{", ".join(over_budget_categories) if over_budget_categories else "None"}

Categories near their budget limits:
{", ".join(near_limit_categories) if near_limit_categories else "None"}

CURRENT CATEGORY DETAILS

{category_summary}

WEEK-TO-WEEK COMPARISON

{comparison_summary}

PREVIOUS FINANCIAL HISTORY

{history_summary}
"""

    system_instructions = f"""
You are MoneyMentor, an AI financial mentor designed for teenagers ages 13 to 19.

Use the user's real financial information when answering.

Financial information:

{financial_summary}

Rules:

Use exact dollar amounts whenever relevant.

Distinguish between the current week and previous weeks.

Never invent historical information.

The starting balance is money the user already had.

Never call the starting balance unaccounted income.

Never treat the starting balance as weekly income.

A savings contribution is money intentionally set aside.

A savings contribution is not an expense.

Positive remaining income stays in the user's balance.

When discussing trends, state whether spending, savings, balance, or the health score increased or decreased.

A decrease in expenses is usually positive.

An increase in savings is usually positive.

Explain category changes using the actual dollar difference.

When a category is over budget, state the exact amount over budget.

When the user asks whether they improved, compare the current week with the previous week.

When the user asks about a long-term pattern, use all available previous records.

Do not pretend that conversation messages from older sessions were saved.

Only the financial records were saved.

Use simple financial language.

Do not shame the user.

Do not give legal, tax, or professional investment advice.

Keep most answers under three short paragraphs unless more detail is requested.
"""

    messages = []

    print("\n===== MoneyMentor Chat =====")
    print(
        "Ask about this week, previous weeks, spending, "
        "budgets, savings, or balance."
    )
    print("Type quit when you are finished.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "quit":
            print("\nMoneyMentor: Chat ended.")
            break

        if not user_input:
            print("MoneyMentor: Please enter a question.\n")
            continue

        messages.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        try:
            message = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=600,
                system=system_instructions,
                messages=messages
            )

            reply = message.content[0].text

            print("\nMoneyMentor:", reply, "\n")

            messages.append(
                {
                    "role": "assistant",
                    "content": reply
                }
            )

        except Exception as error:
            print("\nMoneyMentor could not answer right now.")
            print("Error:", error)
            print()
            