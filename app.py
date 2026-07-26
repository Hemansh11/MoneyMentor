import streamlit as st

from ai_mentor import (
    build_comparison,
    create_anthropic_client,
    create_mentor_system_prompt,
    generate_weekly_report,
    get_mentor_reply
)

from auth import (
    authenticate_user,
    register_user
)

from database import (
    get_all_weeks,
    get_latest_week,
    get_next_week_number,
    initialize_database,
    save_weekly_record
)

from finance import calculate_financial_results


st.set_page_config(
    page_title="MoneyMentor",
    page_icon="💰",
    layout="wide"
)


initialize_database()


def initialize_session_state():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "username": None,
        "latest_results": None,
        "latest_week_number": None,
        "weekly_report": None,
        "chat_messages": []
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_session_state()


def log_user_in(user):
    st.session_state.logged_in = True
    st.session_state.user_id = user["id"]
    st.session_state.username = user["username"]
    st.session_state.latest_results = None
    st.session_state.latest_week_number = None
    st.session_state.weekly_report = None
    st.session_state.chat_messages = []


def log_user_out():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.latest_results = None
    st.session_state.latest_week_number = None
    st.session_state.weekly_report = None
    st.session_state.chat_messages = []


def get_client():
    try:
        api_key = st.secrets[
            "ANTHROPIC_API_KEY"
        ]

        return create_anthropic_client(
            api_key
        )

    except KeyError:
        st.error(
            "Anthropic API key was not found in "
            ".streamlit/secrets.toml."
        )

        return None


def show_change_metric(
    column,
    label,
    current_value,
    change,
    money=False,
    suffix=""
):
    if money:
        displayed_value = (
            f"${current_value:.2f}"
        )

        if change is None:
            delta = None
        else:
            delta = f"${change:.2f}"

    else:
        displayed_value = (
            f"{current_value:.1f}{suffix}"
        )

        if change is None:
            delta = None
        else:
            delta = (
                f"{change:.1f}{suffix}"
            )

    column.metric(
        label,
        displayed_value,
        delta
    )


def show_dashboard(
    current_week,
    previous_week
):
    comparison = build_comparison(
        current_week,
        previous_week
    )

    st.header(
        f"Week {current_week['week_number']} Dashboard"
    )

    first, second, third = st.columns(3)

    show_change_metric(
        first,
        "Weekly Expenses",
        current_week["weekly_expenses"],
        comparison["expense_change"],
        money=True
    )

    show_change_metric(
        second,
        "Savings Contribution",
        current_week["savings"],
        comparison["savings_change"],
        money=True
    )

    show_change_metric(
        third,
        "Projected Balance",
        current_week["projected_balance"],
        comparison["balance_change"],
        money=True
    )

    fourth, fifth, sixth = st.columns(3)

    show_change_metric(
        fourth,
        "Weekly Income",
        current_week["weekly_income"],
        None,
        money=True
    )

    show_change_metric(
        fifth,
        "Savings Rate",
        current_week["savings_rate"],
        None,
        suffix="%"
    )

    show_change_metric(
        sixth,
        "Health Score",
        current_week["health_score"],
        comparison["health_score_change"],
        suffix=" points"
    )

    st.subheader("Category Budget Tracking")

    for category in current_week["spending"]:
        spent = current_week[
            "spending"
        ][category]

        budget = current_week[
            "budgets"
        ][category]

        result = current_week[
            "budget_results"
        ][category]

        left, right = st.columns(
            [4, 1]
        )

        with left:
            st.write(
                f"**{category}**"
            )

            st.write(
                f"${spent:.2f} spent of "
                f"${budget:.2f} budget"
            )

            if budget > 0:
                progress_value = min(
                    spent / budget,
                    1.0
                )
            else:
                progress_value = (
                    1.0 if spent > 0 else 0.0
                )

            st.progress(
                progress_value
            )

        with right:
            st.write(
                f"{result['percentage_used']:.1f}%"
            )

        if result["status"] == "Over budget":
            st.error(
                f"{category} is over budget by "
                f"${abs(result['amount_remaining']):.2f}."
            )

        elif result["status"] == "Near limit":
            st.warning(
                f"{category} is near its limit. "
                f"${result['amount_remaining']:.2f} remains."
            )

        else:
            st.success(
                f"${result['amount_remaining']:.2f} remains."
            )

    st.subheader("Week-to-Week Category Changes")

    if previous_week is None:
        st.info(
            "Save another week to unlock comparisons."
        )

    else:
        for category, change in comparison[
            "category_changes"
        ].items():
            if change > 0:
                st.write(
                    f"**{category}:** spending increased by "
                    f"${change:.2f}"
                )

            elif change < 0:
                st.write(
                    f"**{category}:** spending decreased by "
                    f"${abs(change):.2f}"
                )

            else:
                st.write(
                    f"**{category}:** no change"
                )


def show_financial_form(user_id):
    latest_week = get_latest_week(
        user_id
    )

    next_week_number = get_next_week_number(
        user_id
    )

    st.header(
        f"Enter Week {next_week_number}"
    )

    if latest_week is None:
        st.info(
            "This is your first week. "
            "Enter your current starting balance."
        )

        automatic_starting_balance = None

    else:
        automatic_starting_balance = (
            latest_week["projected_balance"]
        )

        st.info(
            f"Starting balance carried over from "
            f"Week {latest_week['week_number']}: "
            f"${automatic_starting_balance:.2f}"
        )

    with st.form(
        "weekly_finance_form"
    ):
        weekly_income = st.number_input(
            "Weekly income",
            min_value=0.01,
            value=300.00,
            step=10.00,
            format="%.2f"
        )

        if automatic_starting_balance is None:
            starting_balance = st.number_input(
                "Current starting balance",
                min_value=0.00,
                value=0.00,
                step=10.00,
                format="%.2f"
            )

        else:
            starting_balance = (
                automatic_starting_balance
            )

            st.number_input(
                "Starting balance",
                min_value=0.00,
                value=float(
                    automatic_starting_balance
                ),
                format="%.2f",
                disabled=True
            )

        st.subheader("Actual Spending")

        left, right = st.columns(2)

        with left:
            food = st.number_input(
                "Food spending",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

            transportation = st.number_input(
                "Transportation spending",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

            shopping = st.number_input(
                "Shopping spending",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

        with right:
            entertainment = st.number_input(
                "Entertainment spending",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

            other = st.number_input(
                "Other spending",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

            savings = st.number_input(
                "Savings contribution",
                min_value=0.00,
                value=0.00,
                step=5.00,
                format="%.2f"
            )

        st.subheader("Category Budgets")

        left, right = st.columns(2)

        with left:
            food_budget = st.number_input(
                "Food budget",
                min_value=0.00,
                value=50.00,
                step=5.00,
                format="%.2f"
            )

            transportation_budget = (
                st.number_input(
                    "Transportation budget",
                    min_value=0.00,
                    value=30.00,
                    step=5.00,
                    format="%.2f"
                )
            )

            shopping_budget = st.number_input(
                "Shopping budget",
                min_value=0.00,
                value=40.00,
                step=5.00,
                format="%.2f"
            )

        with right:
            entertainment_budget = (
                st.number_input(
                    "Entertainment budget",
                    min_value=0.00,
                    value=40.00,
                    step=5.00,
                    format="%.2f"
                )
            )

            other_budget = st.number_input(
                "Other budget",
                min_value=0.00,
                value=20.00,
                step=5.00,
                format="%.2f"
            )

        submitted = st.form_submit_button(
            "Analyze and Save Week",
            use_container_width=True
        )

    if submitted:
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

        results = calculate_financial_results(
            weekly_income=weekly_income,
            starting_balance=starting_balance,
            spending=spending,
            savings=savings,
            budgets=budgets
        )

        saved = save_weekly_record(
            user_id=user_id,
            week_number=next_week_number,
            results=results
        )

        if saved:
            st.session_state.latest_results = results
            st.session_state.latest_week_number = (
                next_week_number
            )
            st.session_state.weekly_report = None
            st.session_state.chat_messages = []

            st.success(
                f"Week {next_week_number} saved successfully."
            )

            st.rerun()

        else:
            st.error(
                "The week could not be saved."
            )


def show_history(saved_weeks):
    st.header("Saved Financial History")

    for week in reversed(saved_weeks):
        with st.expander(
            f"Week {week['week_number']}"
        ):
            first, second, third = st.columns(3)

            first.metric(
                "Income",
                f"${week['weekly_income']:.2f}"
            )

            second.metric(
                "Expenses",
                f"${week['weekly_expenses']:.2f}"
            )

            third.metric(
                "Savings",
                f"${week['savings']:.2f}"
            )

            fourth, fifth, sixth = st.columns(3)

            fourth.metric(
                "Starting Balance",
                f"${week['starting_balance']:.2f}"
            )

            fifth.metric(
                "Projected Balance",
                f"${week['projected_balance']:.2f}"
            )

            sixth.metric(
                "Health Score",
                f"{week['health_score']}/100"
            )


def show_ai_tools(saved_weeks):
    if not saved_weeks:
        return

    current_week = saved_weeks[-1]

    if len(saved_weeks) >= 2:
        previous_week = saved_weeks[-2]
    else:
        previous_week = None

    client = get_client()

    if client is None:
        return

    st.header("AI Weekly Report")

    if st.session_state.weekly_report is None:
        if st.button(
            "Generate AI Weekly Report",
            use_container_width=True
        ):
            with st.spinner(
                "MoneyMentor is analyzing your finances..."
            ):
                try:
                    report = generate_weekly_report(
                        client=client,
                        current_week=current_week,
                        previous_week=previous_week,
                        all_weeks=saved_weeks
                    )

                    st.session_state.weekly_report = (
                        report
                    )

                except Exception as error:
                    st.error(
                        f"The report could not be generated. "
                        f"{error}"
                    )

    if st.session_state.weekly_report:
        st.write(
            st.session_state.weekly_report
        )

    st.header("Chat With MoneyMentor")

    system_prompt = create_mentor_system_prompt(
        current_week=current_week,
        previous_week=previous_week,
        all_weeks=saved_weeks
    )

    for message in st.session_state.chat_messages:
        with st.chat_message(
            message["role"]
        ):
            st.write(
                message["content"]
            )

    user_question = st.chat_input(
        "Ask about spending, savings, budgets, or progress"
    )

    if user_question:
        st.session_state.chat_messages.append(
            {
                "role": "user",
                "content": user_question
            }
        )

        with st.chat_message("user"):
            st.write(user_question)

        with st.chat_message("assistant"):
            with st.spinner(
                "MoneyMentor is thinking..."
            ):
                try:
                    reply = get_mentor_reply(
                        client=client,
                        system_prompt=system_prompt,
                        messages=st.session_state.chat_messages
                    )

                    st.write(reply)

                    st.session_state.chat_messages.append(
                        {
                            "role": "assistant",
                            "content": reply
                        }
                    )

                except Exception as error:
                    st.error(
                        f"MoneyMentor could not respond. "
                        f"{error}"
                    )


st.title("💰 MoneyMentor")

st.caption(
    "AI-powered financial mentorship for teenagers"
)


if not st.session_state.logged_in:
    login_tab, register_tab = st.tabs(
        [
            "Log In",
            "Create Account"
        ]
    )

    with login_tab:
        st.subheader("Log in")

        with st.form("login_form"):
            login_username = st.text_input(
                "Username"
            )

            login_password = st.text_input(
                "Password",
                type="password"
            )

            login_submitted = st.form_submit_button(
                "Log In",
                use_container_width=True
            )

        if login_submitted:
            user = authenticate_user(
                login_username,
                login_password
            )

            if user is None:
                st.error(
                    "Incorrect username or password."
                )

            else:
                log_user_in(user)
                st.rerun()

    with register_tab:
        st.subheader("Create an account")

        with st.form("registration_form"):
            new_username = st.text_input(
                "Choose a username"
            )

            new_password = st.text_input(
                "Choose a password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm your password",
                type="password"
            )

            registration_submitted = (
                st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )
            )

        if registration_submitted:
            success, message = register_user(
                new_username,
                new_password,
                confirm_password
            )

            if success:
                st.success(message)

            else:
                st.error(message)

else:
    top_left, top_right = st.columns(
        [4, 1]
    )

    with top_left:
        st.success(
            f"Logged in as "
            f"{st.session_state.username}"
        )

    with top_right:
        if st.button(
            "Log Out",
            use_container_width=True
        ):
            log_user_out()
            st.rerun()

    user_id = st.session_state.user_id

    saved_weeks = get_all_weeks(
        user_id
    )

    navigation = st.radio(
        "Choose a section",
        [
            "Dashboard",
            "Enter New Week",
            "History",
            "AI Mentor"
        ],
        horizontal=True
    )

    if navigation == "Dashboard":
        if not saved_weeks:
            st.info(
                "Enter your first week to create your dashboard."
            )

        else:
            current_week = saved_weeks[-1]

            previous_week = (
                saved_weeks[-2]
                if len(saved_weeks) >= 2
                else None
            )

            show_dashboard(
                current_week,
                previous_week
            )

    elif navigation == "Enter New Week":
        show_financial_form(
            user_id
        )

    elif navigation == "History":
        if not saved_weeks:
            st.info(
                "No financial history has been saved."
            )

        else:
            show_history(
                saved_weeks
            )

    elif navigation == "AI Mentor":
        if not saved_weeks:
            st.info(
                "Save at least one week before using the AI mentor."
            )

        else:
            show_ai_tools(
                saved_weeks
            )