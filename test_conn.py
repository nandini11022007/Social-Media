import psycopg2
import getpass

def test_connection():
    print("--- PostgreSQL Connection Tester ---")
    print("The error 'password authentication failed' means the password in main.py is incorrect.")
    
    host = input("Host (default: localhost): ") or "localhost"
    database = input("Database (default: postgres): ") or "postgres"
    user = input("Username (default: postgres): ") or "postgres"
    
    print(f"\nAttempting to connect to '{database}' as user '{user}'...")
    
    while True:
        password = getpass.getpass(f"Enter password for {user}: ")
        
        try:
            conn = psycopg2.connect(
                host=host,
                database=database,
                user=user,
                password=password
            )
            print("\n✅ SUCCESS! Connection established.")
            print(f"Please update 'main.py' with:")
            print(f'    "user": "{user}",')
            print(f'    "password": "{password}"')
            conn.close()
            break
        except psycopg2.OperationalError as e:
            print(f"\n❌ Failed: {e}")
            print("Try again (or Press Ctrl+C to exit).")

if __name__ == "__main__":
    try:
        test_connection()
    except KeyboardInterrupt:
        print("\nExiting...")
