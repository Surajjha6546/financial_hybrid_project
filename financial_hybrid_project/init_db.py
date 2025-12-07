"""
Standalone DB initializer for financial_hybrid_project.

Usage (from project root):
    python init_db.py

This will:
- Create finance.db (if not exists)
- Create all tables
- Seed data from CSVs in /data if tables are empty
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.db_manager import init_db  # type: ignore


def main():
    print("🔧 Initializing database (finance.db)...")
    init_db()
    print("✅ Database init complete.")
    print("   - Tables ensured")
    print("   - CSV seeding done if tables were empty")


if __name__ == "__main__":
    main()
