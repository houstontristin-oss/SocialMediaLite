"""Command-line interface for SocialMediaLite."""
import sqlite3
from getpass import getpass

import services as app
from database import initialize


def show(rows):
    for row in rows:
        print(" | ".join(str(value) for value in row))
    if not rows:
        print("Nothing to display.")

def menu(user_id):
    actions = {
        "1": lambda: show([app.profile(user_id)]),
        "2": lambda: app.update_bio(user_id, input("Bio: ")),
        "3": lambda: show(app.posts(user_id)),
        "4": lambda: app.publish(user_id, input("Post: ")),
        "5": lambda: show(app.connections(user_id, True)),
        "6": lambda: show(app.connections(user_id, False)),
        "7": lambda: app.follow(user_id, input("Username: ")),
        "8": lambda: app.unfollow(user_id, input("Username: ")),
        "9": lambda: show(app.feed(user_id)),
    }
    while True:
        print("\n1 Profile | 2 Edit bio | 3 My posts | 4 Publish")
        print("5 Followers | 6 Following | 7 Follow | 8 Unfollow | 9 Feed | 0 Logout")
        choice = input("> ")
        if choice == "0":
            return
        try:
            if choice in actions:
                actions[choice]()
            else:
                print("Invalid selection.")
        except (ValueError, sqlite3.IntegrityError) as exc:
            print(f"Unable to complete action: {exc}")

def main():
    initialize()
    while True:
        choice = input("\nSocialMediaLite | 1 Sign in | 2 Register | 0 Exit\n> ")
        try:
            if choice == "0":
                return
            if choice == "2":
                app.register(input("Username: "), input("Email: "), getpass("Password: "))
                print("Account created.")
            elif choice == "1":
                user_id = app.authenticate(input("Username: "), getpass("Password: "))
                if user_id is None:
                    print("Invalid credentials.")
                else:
                    menu(user_id)
        except ValueError as exc:
            print(exc)
        except sqlite3.IntegrityError:
            print("Username or email already exists.")

if __name__ == "__main__":
    main()
