import json
import sqlite3
from pathlib import Path


DATABASE_PATH = (
    Path(__file__).parent
    / "moneymentor.db"
)


def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS weekly_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                week_number INTEGER NOT NULL,
                weekly_income REAL NOT NULL,
                starting_balance REAL NOT NULL,
                weekly_expenses REAL NOT NULL,
                savings REAL NOT NULL,
                total_allocated REAL NOT NULL,
                remaining_weekly_income REAL NOT NULL,
                projected_balance REAL NOT NULL,
                savings_rate REAL NOT NULL,
                health_score INTEGER NOT NULL,
                largest_category TEXT NOT NULL,
                largest_amount REAL NOT NULL,
                spending_data TEXT NOT NULL,
                budget_data TEXT NOT NULL,
                budget_results TEXT NOT NULL,
                over_budget_categories TEXT NOT NULL,
                near_limit_categories TEXT NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (
                    user_id
                ) REFERENCES users(id),
                UNIQUE (
                    user_id,
                    week_number
                )
            )
            """
        )


def create_user(
    username,
    password_hash,
    salt
):
    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users (
                    username,
                    password_hash,
                    salt
                )
                VALUES (?, ?, ?)
                """,
                (
                    username,
                    password_hash,
                    salt
                )
            )

            return cursor.lastrowid

    except sqlite3.IntegrityError:
        return None


def get_user_by_username(username):
    with get_connection() as connection:
        user = connection.execute(
            """
            SELECT
                id,
                username,
                password_hash,
                salt,
                created_at
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

    return user


def get_user_by_id(user_id):
    with get_connection() as connection:
        user = connection.execute(
            """
            SELECT
                id,
                username,
                created_at
            FROM users
            WHERE id = ?
            """,
            (user_id,)
        ).fetchone()

    return user


def count_users():
    with get_connection() as connection:
        result = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM users
            """
        ).fetchone()

    return result["total"]


def get_next_week_number(user_id):
    with get_connection() as connection:
        result = connection.execute(
            """
            SELECT MAX(
                week_number
            ) AS latest_week
            FROM weekly_records
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

    latest_week = result["latest_week"]

    if latest_week is None:
        return 1

    return latest_week + 1


def get_latest_week(user_id):
    with get_connection() as connection:
        record = connection.execute(
            """
            SELECT *
            FROM weekly_records
            WHERE user_id = ?
            ORDER BY week_number DESC
            LIMIT 1
            """,
            (user_id,)
        ).fetchone()

    if record is None:
        return None

    return convert_record_to_dictionary(
        record
    )


def get_all_weeks(user_id):
    with get_connection() as connection:
        records = connection.execute(
            """
            SELECT *
            FROM weekly_records
            WHERE user_id = ?
            ORDER BY week_number ASC
            """,
            (user_id,)
        ).fetchall()

    return [
        convert_record_to_dictionary(record)
        for record in records
    ]


def save_weekly_record(
    user_id,
    week_number,
    results
):
    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO weekly_records (
                    user_id,
                    week_number,
                    weekly_income,
                    starting_balance,
                    weekly_expenses,
                    savings,
                    total_allocated,
                    remaining_weekly_income,
                    projected_balance,
                    savings_rate,
                    health_score,
                    largest_category,
                    largest_amount,
                    spending_data,
                    budget_data,
                    budget_results,
                    over_budget_categories,
                    near_limit_categories
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?, ?, ?, ?, ?
                )
                """,
                (
                    user_id,
                    week_number,
                    results["weekly_income"],
                    results["starting_balance"],
                    results["weekly_expenses"],
                    results["savings"],
                    results["total_allocated"],
                    results[
                        "remaining_weekly_income"
                    ],
                    results["projected_balance"],
                    results["savings_rate"],
                    results["health_score"],
                    results["largest_category"],
                    results["largest_amount"],
                    json.dumps(
                        results["spending"]
                    ),
                    json.dumps(
                        results["budgets"]
                    ),
                    json.dumps(
                        results["budget_results"]
                    ),
                    json.dumps(
                        results[
                            "over_budget_categories"
                        ]
                    ),
                    json.dumps(
                        results[
                            "near_limit_categories"
                        ]
                    )
                )
            )

        return True

    except sqlite3.IntegrityError:
        return False


def convert_record_to_dictionary(record):
    return {
        "id": record["id"],
        "user_id": record["user_id"],
        "week_number": record["week_number"],
        "weekly_income": record[
            "weekly_income"
        ],
        "starting_balance": record[
            "starting_balance"
        ],
        "weekly_expenses": record[
            "weekly_expenses"
        ],
        "savings": record["savings"],
        "total_allocated": record[
            "total_allocated"
        ],
        "remaining_weekly_income": record[
            "remaining_weekly_income"
        ],
        "projected_balance": record[
            "projected_balance"
        ],
        "savings_rate": record[
            "savings_rate"
        ],
        "health_score": record[
            "health_score"
        ],
        "largest_category": record[
            "largest_category"
        ],
        "largest_amount": record[
            "largest_amount"
        ],
        "spending": json.loads(
            record["spending_data"]
        ),
        "budgets": json.loads(
            record["budget_data"]
        ),
        "budget_results": json.loads(
            record["budget_results"]
        ),
        "over_budget_categories": json.loads(
            record[
                "over_budget_categories"
            ]
        ),
        "near_limit_categories": json.loads(
            record[
                "near_limit_categories"
            ]
        ),
        "created_at": record["created_at"]
    }