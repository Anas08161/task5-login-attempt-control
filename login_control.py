import base64
import getpass
import hashlib
import hmac
import json
import math
import os
import time
from datetime import datetime

MAX_ATTEMPTS = 3
LOCKOUT_SECONDS = 30
USERS_FILE = "users.json"
LOG_FILE = "login_attempts.log"

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        600000,
    )

def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}

def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=2)

def log_attempt(username, result, attempts_left):
    time_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"{time_text} | username={username} | result={result} | attempts_left={attempts_left}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(line)

def create_account():
    username = input("Enter username: ").strip()
    if not username:
        print("Error: Username cannot be empty.")
        return

    users = load_users()
    if username in users:
        print("Error: Username already exists.")
        return

    password = getpass.getpass("Enter password (hidden): ")
    confirm = getpass.getpass("Confirm password (hidden): ")

    if not password:
        print("Error: Password cannot be empty.")
        return
    if password != confirm:
        print("Error: Passwords do not match.")
        return

    salt = os.urandom(16)
    password_hash = hash_password(password, salt)

    users[username] = {
        "salt": base64.b64encode(salt).decode(),
        "password_hash": base64.b64encode(password_hash).decode(),
        "failed_attempts": 0,
        "locked_until": 0,
    }
    save_users(users)
    print("Account created successfully. Now login with same username.")

def login():
    username = input("Enter username: ").strip()
    if not username:
        print("Error: Username cannot be empty.")
        return

    password = getpass.getpass("Enter password (hidden): ")
    if not password:
        print("Error: Password cannot be empty.")
        return

    users = load_users()
    user = users.get(username)
    now = time.time()

    if user and user["locked_until"] > now:
        remaining = math.ceil(user["locked_until"] - now)
        print(f"Account locked. Try again after {remaining} seconds.")
        log_attempt(username, "LOCKED", 0)
        return

    if user and user["locked_until"] and user["locked_until"] <= now:
        user["failed_attempts"] = 0
        user["locked_until"] = 0

    if not user:
        print("Invalid username or password.")
        log_attempt(username, "FAILED", MAX_ATTEMPTS)
        time.sleep(1)
        return

    salt = base64.b64decode(user["salt"])
    expected_hash = base64.b64decode(user["password_hash"])
    actual_hash = hash_password(password, salt)

    if hmac.compare_digest(actual_hash, expected_hash):
        user["failed_attempts"] = 0
        user["locked_until"] = 0
        save_users(users)
        print("Login successful.")
        log_attempt(username, "SUCCESS", MAX_ATTEMPTS)
        return

    user["failed_attempts"] += 1
    attempts_left = max(0, MAX_ATTEMPTS - user["failed_attempts"])

    if user["failed_attempts"] >= MAX_ATTEMPTS:
        user["locked_until"] = now + LOCKOUT_SECONDS
        save_users(users)
        print("Invalid username or password.")
        print(f"Account locked for {LOCKOUT_SECONDS} seconds.")
        log_attempt(username, "LOCKED", 0)
        return

    save_users(users)
    print("Invalid username or password.")
    print(f"Attempts left: {attempts_left}")
    log_attempt(username, "FAILED", attempts_left)

    delay = user["failed_attempts"]
    word = "second" if delay == 1 else "seconds"
    print(f"Wait {delay} {word} before next try.")
    time.sleep(delay)

def main():
    while True:
        print("")
        print("Login Attempt Control")
        print("1. Create account")
        print("2. Login")
        print("3. Exit")

        choice = input("Enter choice (1, 2 or 3): ").strip()

        if choice == "1":
            create_account()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Exit.")
            break
        else:
            print("Error: Enter 1, 2 or 3 only.")

if __name__ == "__main__":
    main()
