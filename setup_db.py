import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Config - connecting to default 'postgres' database first to create the new one
DB_CONFIG = {
    "dbname": "postgres",  # Default database to connect to
    "user": "postgres",
    "password": "root",    # The password you entered
    "host": "localhost",
    "port": "5432"
}

TARGET_DB = "social_media_db"

def create_database():
    try:
        # Connect to default 'postgres' database
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()

        # Check if database exists
        cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{TARGET_DB}'")
        exists = cur.fetchone()

        if not exists:
            print(f"⚙️  Creating database '{TARGET_DB}'...")
            cur.execute(f"CREATE DATABASE {TARGET_DB}")
            print(f"✅ Database '{TARGET_DB}' created successfully!")
        else:
            print(f"✅ Database '{TARGET_DB}' already exists.")

        cur.close()
        conn.close()

    except Exception as e:
        print(f"❌ Error: {e}")
        print("Tip: Check if your password is correct and PostgreSQL is running.")

if __name__ == "__main__":
    create_database()
