import sqlite3
import pwinput

def login():
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    print("Welcome to the Social Media Lite")
    while True:
        username = input("Username: ")
        password = pwinput.pwinput("Password: ")

        cur.execute("SELECT user_id, password FROM users WHERE username = ?", (username,))
        row = cur.fetchone()

        if row is None:
            print("User not found\n")
        else:
            if row[1] == password:
                print("successful login\n")
                conn.close()
                return row[0]  # return the user_id after login
            else:
                print("Access denied\n")


def view_user_info(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cur.fetchone()
    conn.close()

    print("\n=== USER INFO ===")
    print(f"User ID: {user[0]}")
    print(f"Email: {user[1]}")
    print(f"Username: {user[2]}")
    print(f"Password: {user[3]}")
    print(f"Account Created: {user[4]}")
    print(f"First Name: {user[5]}")
    print(f"Last Name: {user[6]}")
    print(f"Birth Date: {user[7]}")
    print("=================\n")


def change_user_info(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    print("\nWhich field would you like to edit?")
    print("1. Email")
    print("2. Username")
    print("3. Password")
    print("4. First Name")
    print("5. Last Name")
    print("6. Birth Date")

    choice = input("Enter your choice: ")

    fields = {
        '1': 'email_id',
        '2': 'username',
        '3': 'password',
        '4': 'first_name',
        '5': 'last_name',
        '6': 'birth_date'
    }

    if choice in fields:
        new_value = input("Enter new value: ")
        cur.execute(f"UPDATE users SET {fields[choice]} = ? WHERE user_id = ?", (new_value, user_id))
        conn.commit()
        print("Information updated successfully!\n")
    else:
        print("Invalid choice.\n")

    conn.close()


def view_posts(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    cur.execute("SELECT post, posted_date FROM posts WHERE user_id = ?", (user_id,))
    records = cur.fetchall()
    conn.close()

    print("\n=== USER POSTS ===")
    if not records:
        print("No posts yet.")
    else:
        for post, date in records:
            print(f"- ({date}) {post}")
    print("==================\n")


def publish_post(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    post = input("\nWrite your post: ")
    date = input("Enter posted date (e.g. 2/15/2025): ")

    cur.execute("INSERT INTO posts (user_id, post, posted_date) VALUES (?, ?, ?)", (user_id, post, date))
    conn.commit()
    conn.close()

    print("Post published!\n")


def view_followers(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    cur.execute("""
        SELECT u.username 
        FROM followers f
        JOIN users u ON f.user_id = u.user_id
        WHERE f.follow_id = ?
    """, (user_id,))

    followers = cur.fetchall()
    conn.close()

    print("\n=== FOLLOWERS ===")
    if not followers:
        print("No followers yet.")
    else:
        for follower in followers:
            print("- " + follower[0])
    print("=================\n")


def view_following(user_id):
    conn = sqlite3.connect('social_media.db')
    cur = conn.cursor()

    cur.execute("""
        SELECT u.username 
        FROM followers f
        JOIN users u ON f.follow_id = u.user_id
        WHERE f.user_id = ?
    """, (user_id,))

    following = cur.fetchall()
    conn.close()

    print("\n=== FOLLOWING ===")
    if not following:
        print("Not following anyone yet.")
    else:
        for person in following:
            print("- " + person[0])
    print("=================\n")


def main_menu(user_id):
    while True:
        print("1. View all user info")
        print("2. Change user info")
        print("3. View all posts by the user")
        print("4. Publish new post")
        print("5. View all followers")
        print("6. View all following")
        print("7. Log out")

        choice = input("Select an option: ")

        if choice == "1":
            view_user_info(user_id)
        elif choice == "2":
            change_user_info(user_id)
        elif choice == "3":
            view_posts(user_id)
        elif choice == "4":
            publish_post(user_id)
        elif choice == "5":
            view_followers(user_id)
        elif choice == "6":
            view_following(user_id)
        elif choice == "7":
            print("Logging out...\n")
            break
        else:
            print("Invalid selection, try again.\n")


if __name__ == "__main__":
    user_id = login()
    main_menu(user_id)
