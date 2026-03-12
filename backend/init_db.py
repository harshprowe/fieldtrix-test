"""
init_db.py — Run once on Railway startup to create tables and seed data.
Safe to re-run (all inserts use ON CONFLICT DO NOTHING).
"""
import os
import sys
import glob

# Ensure we can import from app/
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.extensions import db

MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), "migrations")


def init_db():
    app = create_app()
    with app.app_context():
        print(">>> Creating all tables...")
        db.create_all()
        print(">>> Tables created.")

        print(">>> Running migrations...")
        # Get all SQL files in migrations directory, sorted by number
        migration_files = sorted(glob.glob(os.path.join(MIGRATIONS_DIR, "*.sql")))
        
        for migration_file in migration_files:
            print(f"\n  Running: {os.path.basename(migration_file)}")
            with open(migration_file, "r") as f:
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
        
        print("\n>>> All migrations applied.")


if __name__ == "__main__":
    init_db()
    print(">>> DB initialisation complete.")
