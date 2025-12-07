from src.auth_manager import ensure_user_table, create_user

ensure_user_table()
create_user("admin", "admin123", "admin")

print("Users table reset successfully.")
