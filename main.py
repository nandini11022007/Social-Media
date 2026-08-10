import psycopg2
from datetime import datetime
from collections import Counter

# ---------- Database Config ----------
DB_CONFIG = {
    "dbname": "social_media_db",
    "user": "postgres",
    "password": "root",
    "host": "localhost",
    "port": "5432"
}

def get_db_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return None

def init_db():
    conn = get_db_connection()
    if conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password VARCHAR(100) NOT NULL,
                name VARCHAR(100),
                bio TEXT
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                time TIMESTAMP NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS likes (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                post_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (post_id) REFERENCES posts(id)
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS comments (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                post_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (post_id) REFERENCES posts(id)
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS shares (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                post_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (post_id) REFERENCES posts(id)
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS notifications (
                id SERIAL PRIMARY KEY,
                to_user_id INTEGER NOT NULL,
                message TEXT NOT NULL,
                time TIMESTAMP NOT NULL,
                read BOOLEAN DEFAULT FALSE,
                FOREIGN KEY (to_user_id) REFERENCES users(id)
            );
        """)
        conn.commit()
        cur.close()
        conn.close()



# Initialize Database
init_db()
print("✅ Database initialized")

# ---------- Notification Functions (Database) ----------
def add_notification(to_user_id, message):
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO notifications (to_user_id, message, time, read)
        VALUES (%s, %s, %s, %s)
    """, (to_user_id, message, datetime.now(), False))
    conn.commit()
    cur.close()
    conn.close()

def show_notifications(user_id):
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    cur.execute("SELECT id, message, time, read FROM notifications WHERE to_user_id = %s ORDER BY time DESC", (user_id,))
    notes = cur.fetchall()

    if not notes:
        print("📭 No notifications")
        cur.close()
        conn.close()
        return

    print("\n🔔 Notifications")
    for note_id, message, time, read in notes:
        status = "🆕" if not read else "✔️"
        print(f"{status} {message} | {time}")
    
    # Mark all as read
    cur.execute("UPDATE notifications SET read = TRUE WHERE to_user_id = %s", (user_id,))
    conn.commit()
    cur.close()
    conn.close()

# ---------- User Functions (PostgreSQL) ----------
def register():
    username = input("Username: ")
    conn = get_db_connection()
    if not conn: return

    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = %s", (username,))
    if cur.fetchone():
        print("❌ Username exists")
        cur.close()
        conn.close()
        return

    password = input("Password: ")
    name = input("Full name: ")
    
    cur.execute("INSERT INTO users (username, password, name, bio) VALUES (%s, %s, %s, %s)",
                (username, password, name, ""))
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Registered")

def login():
    username = input("Username: ")
    password = input("Password: ")
    
    conn = get_db_connection()
    if not conn: return None

    cur = conn.cursor()
    cur.execute("SELECT id, username, name, bio FROM users WHERE username = %s AND password = %s", (username, password))
    user = cur.fetchone()
    cur.close()
    conn.close()

    if user:
        # Convert tuple to dictionary to match previous structure
        user_dict = {
            "id": user[0],
            "username": user[1],
            "name": user[2],
            "bio": user[3]
        }
        print("👋 Welcome", user_dict["name"])
        return user_dict
    
    print("❌ Login failed")
    return None

# ---------- Post Functions (Database) ----------
def create_post(user_id):
    conn = get_db_connection()
    if not conn: return
    
    content = input("Post content: ")
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO posts (user_id, content, time)
        VALUES (%s, %s, %s)
    """, (user_id, content, datetime.now()))
    conn.commit()
    cur.close()
    conn.close()
    print("✅ Post created")

def view_posts(user_id):
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    cur.execute("SELECT id, content FROM posts WHERE user_id = %s", (user_id,))
    posts = cur.fetchall()
    
    if not posts:
        print("📝 No posts yet")
    else:
        for post_id, content in posts:
            print(f"ID:{post_id} | {content}")
    
    cur.close()
    conn.close()

def search_posts():
    keyword = input("Keyword: ")
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    cur.execute("SELECT id, content FROM posts WHERE content ILIKE %s", (f"%{keyword}%",))
    posts = cur.fetchall()
    
    if not posts:
        print("❌ No posts found")
    else:
        for post_id, content in posts:
            print(f"ID:{post_id} | {content}")
    
    cur.close()
    conn.close()

def trending():
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    cur.execute("SELECT content FROM posts")
    posts = cur.fetchall()
    
    if not posts:
        print("❌ No posts available")
        cur.close()
        conn.close()
        return
    
    words = []
    for (content,) in posts:
        words.extend(content.lower().split())
    
    print("\n🔥 Trending Words")
    for w, c in Counter(words).most_common(5):
        print(f"#{w} ({c})")
    
    cur.close()
    conn.close()

# ---------- Interaction Functions (Database) ----------
def like_post(user_id):
    pid = int(input("Post ID: "))
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    
    # Add like
    cur.execute("INSERT INTO likes (user_id, post_id) VALUES (%s, %s)", (user_id, pid))
    
    # Get post owner
    cur.execute("SELECT user_id FROM posts WHERE id = %s", (pid,))
    result = cur.fetchone()
    
    if result:
        post_owner = result[0]
        if post_owner != user_id:
            cur.execute("""
                INSERT INTO notifications (to_user_id, message, time, read)
                VALUES (%s, %s, %s, %s)
            """, (post_owner, "❤️ Your post was liked", datetime.now(), False))
    
    conn.commit()
    cur.close()
    conn.close()
    print("❤️ Liked")

def comment_post(user_id):
    pid = int(input("Post ID: "))
    text = input("Comment: ")
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    
    # Add comment
    cur.execute("INSERT INTO comments (user_id, post_id, text) VALUES (%s, %s, %s)", (user_id, pid, text))
    
    # Get post owner
    cur.execute("SELECT user_id FROM posts WHERE id = %s", (pid,))
    result = cur.fetchone()
    
    if result:
        post_owner = result[0]
        if post_owner != user_id:
            cur.execute("""
                INSERT INTO notifications (to_user_id, message, time, read)
                VALUES (%s, %s, %s, %s)
            """, (post_owner, "💬 New comment on your post", datetime.now(), False))
    
    conn.commit()
    cur.close()
    conn.close()
    print("💬 Comment added")

def share_post(user_id):
    pid = int(input("Post ID: "))
    conn = get_db_connection()
    if not conn: return
    
    cur = conn.cursor()
    
    # Add share
    cur.execute("INSERT INTO shares (user_id, post_id) VALUES (%s, %s)", (user_id, pid))
    
    # Get post owner
    cur.execute("SELECT user_id FROM posts WHERE id = %s", (pid,))
    result = cur.fetchone()
    
    if result:
        post_owner = result[0]
        if post_owner != user_id:
            cur.execute("""
                INSERT INTO notifications (to_user_id, message, time, read)
                VALUES (%s, %s, %s, %s)
            """, (post_owner, "🔁 Your post was shared", datetime.now(), False))
    
    conn.commit()
    cur.close()
    conn.close()
    print("🔁 Shared")

# ---------- MAIN MENU (Notebook Friendly) ----------
def main():
    user = None

    while True:
        print("\n--- MAIN MENU ---")
        print("1.Register  2.Login  3.Exit")
        ch = input("Choice: ")

        if ch == "1":
            register()

        elif ch == "2":
            user = login()
            if user:
                while True:
                    print("\n--- USER MENU ---")
                    print("1.Create Post 2.My Posts 3.Search Posts")
                    print("4.Like 5.Comment 6.Share")
                    print("7.Trending 8.Notifications 9.Logout")
                    op = input("Choice: ")

                    if op == "1":
                        create_post(user["id"])
                    elif op == "2":
                        view_posts(user["id"])
                    elif op == "3":
                        search_posts()
                    elif op == "4":
                        like_post(user["id"])
                    elif op == "5":
                        comment_post(user["id"])
                    elif op == "6":
                        share_post(user["id"])
                    elif op == "7":
                        trending()
                    elif op == "8":
                        show_notifications(user["id"])
                    elif op == "9":
                        print("👋 Logged out")
                        break

        elif ch == "3":
            print("👋 Exit")
            break

# ---------- RUN ----------
main()