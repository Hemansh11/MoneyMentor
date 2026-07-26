from sample_data import sample_user

print("MoneyMentor Budget Analyzer")
print("---------------------------")
print("User:", sample_user["name"])
print("Age:", sample_user["age"])
print("Weekly income:", sample_user["weekly_income"])
print("Current balance:", sample_user["current_balance"])

print("\nWeekly Spending:")
for category, amount in sample_user["weekly_spending"].items():
    print(category, ":", "$" + str(amount))
    