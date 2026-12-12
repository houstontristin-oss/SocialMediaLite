import sqlite3
import pandas as pd

def load_data():
    users = pd.read_csv('users.csv')
    posts = pd.read_csv('posts.csv')
    followers = pd.read_csv('followers.csv')

    conn = sqlite3.connect('social_media.db')
    users.to_sql('users', conn, if_exists='replace', index=False)
    posts.to_sql('posts', conn, if_exists='replace', index=False)
    followers.to_sql('followers', conn, if_exists='replace', index=False)
    conn.close()
    print("Database created: social_media.db")

if __name__ == "__main__":
    load_data()
