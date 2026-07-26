import hashlib
import hmac
import os

from database import create_user, get_user_by_username


HASH_ITERATIONS = 600_000


def normalize_username(username):
    return username.strip().lower()


def validate_username(username):
    username = normalize_username(username)

    if len(username) < 3:
        return False, "Username must contain at least 3 characters."

    if len(username) > 30:
        return False, "Username cannot exceed 30 characters."

    allowed_characters = set(
        "abcdefghijklmnopqrstuvwxyz0123456789_-"
    )

    if not all(
        character in allowed_characters
        for character in username
    ):
        return (
            False,
            "Use only letters, numbers, underscores, and hyphens."
        )

    return True, ""


def validate_password(password):
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if not any(character.isalpha() for character in password):
        return False, "Password must contain at least one letter."

    if not any(character.isdigit() for character in password):
        return False, "Password must contain at least one number."

    return True, ""


def generate_salt():
    return os.urandom(16)


def hash_password(password, salt):
    password_bytes = password.encode("utf-8")

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password_bytes,
        salt,
        HASH_ITERATIONS
    )

    return password_hash.hex()


def register_user(username, password, confirm_password):
    username = normalize_username(username)

    username_valid, username_error = validate_username(
        username
    )

    if not username_valid:
        return False, username_error

    password_valid, password_error = validate_password(
        password
    )

    if not password_valid:
        return False, password_error

    if password != confirm_password:
        return False, "Passwords do not match."

    existing_user = get_user_by_username(username)

    if existing_user is not None:
        return False, "That username already exists."

    salt = generate_salt()
    password_hash = hash_password(password, salt)

    user_id = create_user(
        username=username,
        password_hash=password_hash,
        salt=salt.hex()
    )

    if user_id is None:
        return False, "The account could not be created."

    return True, "Account created successfully."


def authenticate_user(username, password):
    username = normalize_username(username)

    user = get_user_by_username(username)

    if user is None:
        return None

    stored_salt = bytes.fromhex(user["salt"])

    entered_password_hash = hash_password(
        password,
        stored_salt
    )

    password_matches = hmac.compare_digest(
        entered_password_hash,
        user["password_hash"]
    )

    if not password_matches:
        return None

    return {
        "id": user["id"],
        "username": user["username"]
    }