def display_money_change(label, change):
    if change > 0:
        print(f"{label:<30} Up ${change:.2f}")
    elif change < 0:
        print(f"{label:<30} Down ${abs(change):.2f}")
    else:
        print(f"{label:<30} No change")


def display_score_change(label, change, suffix=""):
    if change > 0:
        print(f"{label:<30} Up {change:.1f}{suffix}")
    elif change < 0:
        print(f"{label:<30} Down {abs(change):.1f}{suffix}")
    else:
        print(f"{label:<30} No change")


def display_dashboard(
    weekly_income,
    current_balance,
    weekly_expenses,
    savings,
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
    over_budget_categories,
    near_limit_categories,
    history_count,
    comparison
):
    print("\n================================================")
    print("              MONEYMENTOR DASHBOARD")
    print("================================================")

    print("\nCURRENT WEEK OVERVIEW")
    print("------------------------------------------------")
    print(f"Weekly Income:                 ${weekly_income:.2f}")
    print(f"Starting Balance:              ${current_balance:.2f}")
    print(f"Weekly Expenses:               ${weekly_expenses:.2f}")
    print(f"Savings Contribution:          ${savings:.2f}")
    print(
        f"Remaining Weekly Income:       "
        f"${remaining_weekly_income:.2f}"
    )
    print(
        f"Projected Total Balance:       "
        f"${projected_total_balance:.2f}"
    )

    print("\nCATEGORY BUDGET TRACKING")
    print("------------------------------------------------")

    for category in spending:
        spent = spending[category]
        budget = budgets[category]
        result = budget_results[category]

        print(f"\n{category}")
        print(f"Spent:                         ${spent:.2f}")
        print(f"Budget:                        ${budget:.2f}")
        print(
            f"Budget Used:                   "
            f"{result['percentage_used']:.1f}%"
        )

        if result["amount_remaining"] >= 0:
            print(
                f"Remaining:                     "
                f"${result['amount_remaining']:.2f}"
            )
        else:
            print(
                f"Over Budget By:                "
                f"${abs(result['amount_remaining']):.2f}"
            )

        print(f"Status:                        {result['status']}")

    print("\nCURRENT WEEK INSIGHTS")
    print("------------------------------------------------")
    print(
        f"Largest Spending Category:     "
        f"{largest_category} at ${largest_amount:.2f}"
    )
    print(f"Savings Rate:                  {savings_rate:.1f}%")
    print(f"Financial Health Score:        {health_score}/100")

    if overspent_income:
        print("Income Status:                  Over weekly income")
    else:
        print("Income Status:                  Within weekly income")

    if over_budget_categories:
        print(
            "Over-Budget Categories:        "
            + ", ".join(over_budget_categories)
        )
    else:
        print("Over-Budget Categories:        None")

    if near_limit_categories:
        print(
            "Near-Limit Categories:         "
            + ", ".join(near_limit_categories)
        )
    else:
        print("Near-Limit Categories:         None")

    print(f"Previous Weeks Saved:          {history_count}")

    print("\nWEEK-TO-WEEK COMPARISON")
    print("------------------------------------------------")

    if comparison is None:
        print("No previous week exists yet.")
        print("This week will become your first saved record.")

    else:
        print(
            f"Compared with Week "
            f"{comparison['previous_week_number']}:"
        )

        display_money_change(
            "Weekly expenses",
            comparison["expense_change"]
        )

        display_money_change(
            "Savings contribution",
            comparison["savings_change"]
        )

        display_money_change(
            "Projected balance",
            comparison["balance_change"]
        )

        display_score_change(
            "Savings rate",
            comparison["savings_rate_change"],
            "%"
        )

        display_score_change(
            "Health score",
            comparison["health_score_change"],
            " points"
        )

        print("\nCATEGORY SPENDING CHANGES")
        print("------------------------------------------------")

        for category, change in comparison[
            "spending_changes"
        ].items():
            display_money_change(category, change)

    print("================================================")