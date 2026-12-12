import sqlite3

birth_dates = ["10/18/1999", "8/19/1998", "9/29/2001", "11/26/1995", "10/22/2002", "12/22/1999", "10/5/2000", "1/3/2003"]

conn = sqlite3.connect('social_media.db')
cur = conn.cursor()

cur.execute("ALTER TABLE users ADD COLUMN birth_date TEXT")

for i, date in enumerate(birth_dates):
    user_id = i + 1
    cur.execute("UPDATE users SET birth_date = ? WHERE user_id = ?", (date, user_id))

conn.commit()
conn.close()
print("Birth dates added.")
