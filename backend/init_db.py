"""
init_db.py — Run once on Railway startup to create tables and seed data.
Safe to re-run (all inserts use ON CONFLICT DO NOTHING).
"""
import os
import sys

# Ensure we can import from app/
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.extensions import db

SEED_SQL_PATH = os.path.join(os.path.dirname(__file__), "migrations", "002_seed_data.sql")


def init_db():
    app = create_app()
    with app.app_context():
        print(">>> Creating all tables...")
        db.create_all()
        print(">>> Tables created.")

        print(">>> Running seed data...")
        with open(SEED_SQL_PATH, "r") as f:
            sql = f.read()
        # Execute each statement separately
        with db.engine.connect() as conn:
            for statement in sql.split(";"):
                statement = statement.strip()
                if statement:
                    try:
                        conn.execute(db.text(statement))
                    except Exception as e:
                        print(f"    (skipping) {e}")
            conn.commit()
        print(">>> Seed data applied.")


if __name__ == "__main__":
    init_db()
    print(">>> DB initialisation complete.")
