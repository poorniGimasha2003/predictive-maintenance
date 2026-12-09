"""Create an account from the terminal.   Usage:  python create_user.py

Run it once to make the first supervisor account. After that, supervisors add people on the Users page.
"""
import getpass
import re
import sqlite3

from server import db

db.init_db()

name = input("Full name: ").strip()
email = input("Email: ").strip()
password = getpass.getpass("Password (8 to 72 characters): ")

if len(name) < 2:
    raise SystemExit("Please enter a name.")
if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
    raise SystemExit("That doesn't look like an email address.")
if not 8 <= len(password) <= 72:
    raise SystemExit("Password must be 8 to 72 characters.")

try:
    db.create_user(name, email, password, "supervisor")
except sqlite3.IntegrityError:
    raise SystemExit("That email already has an account.")
print(f"Created supervisor account for {email}.")
