def analyze_category_budget(spent, budget):
    if budget == 0:
        if spent == 0:
            return {
                "percentage_used": 0.0,
                "amount_remaining": 0.0,
                "status": "No budget set"
            }

        return {
            "percentage_used": 100.0,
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


def calculate_financial_results(
    weekly_income,
    starting_balance,
    spending,
    savings,
    budgets
):
    weekly_expenses = sum(spending.values())
    total_allocated = weekly_expenses + savings

    remaining_weekly_income = (
        weekly_income - total_allocated
    )

    projected_balance = (
        starting_balance
        + weekly_income
        - weekly_expenses
    )

    savings_rate = (
        savings / weekly_income
    ) * 100

    budget_results = {}

    for category in spending:
        budget_results[category] = analyze_category_budget(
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

    largest_category = max(
        spending,
        key=spending.get
    )

    largest_amount = spending[largest_category]

    smallest_category = min(
        spending,
        key=spending.get
    )

    smallest_amount = spending[smallest_category]

    overspent_income = (
        weekly_expenses > weekly_income
    )

    overallocated_income = (
        total_allocated > weekly_income
    )

    health_score = 100

    if overspent_income:
        health_score -= 30

    if overallocated_income:
        health_score -= 15

    if savings_rate < 10:
        health_score -= 15
    elif savings_rate < 20:
        health_score -= 5

    health_score -= (
        len(over_budget_categories) * 10
    )

    if len(near_limit_categories) >= 3:
        health_score -= 5

    health_score = max(
        0,
        min(100, health_score)
    )

    return {
        "weekly_income": weekly_income,
        "starting_balance": starting_balance,
        "weekly_expenses": weekly_expenses,
        "savings": savings,
        "total_allocated": total_allocated,
        "remaining_weekly_income": remaining_weekly_income,
        "projected_balance": projected_balance,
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