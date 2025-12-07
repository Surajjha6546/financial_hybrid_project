"""
Reset database for financial_hybrid_project.

This script:
1. Deletes finance.db (if exists)
2. Recreates all tables
3. Seeds data from CSV files
4. Prints status messages

Usage (from project root):
    python reset_db.py
"""

import os
from pathlib import Path
import sys

# Ensure we can import db_manager
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.db_manager import init_db  # type: ignore


DB_PATH = ROOT_DIR / "finance.db"


def main():
    # 1. Delete finance.db
    if DB_PATH.exists():
        print(f"🗑 Removing existing database: {DB_PATH}")
        try:
            os.remove(DB_PATH)
            print("✔ finance.db deleted.")
        except Exception as e:
            print(f"❌ Failed to delete database: {e}")
            return
    else:
        print("ℹ No existing finance.db found. Creating fresh DB...")

    # 2. Recreate using init_db()
    print("🔧 Recreating database and seeding from CSV files...")
    try:
        init_db()
        print("✔ Database recreated and seeded successfully.")
    except Exception as e:
        print(f"❌ Error while recreating DB: {e}")
        return

    print("\n🎉 Reset complete. Your database is now fresh and clean!\n")
    print("You can now run:")
    print("   streamlit run app.py")


if __name__ == "__main__":
    main()
