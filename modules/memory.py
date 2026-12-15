
import sqlite3
import json
from pathlib import Path
from datetime import datetime


class UserMemory:

    def __init__(self, db_path="database/synthetic_users.db"):

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.create_tables()

    # Connect to SQLite database
    def connect(self):

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    # Create database tables
    def create_tables(self):

        with self.connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    persona_data TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS interactions (
                    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    product_category TEXT NOT NULL,
                    product_price REAL NOT NULL,
                    behaviour TEXT,
                    purchase_score REAL,
                    purchase_likelihood TEXT,
                    interaction_date TEXT NOT NULL,
                    FOREIGN KEY (user_id)
                    REFERENCES users(user_id)
                    ON DELETE CASCADE
                )
            """)

    # Save or update a synthetic user's profile
    def save_user(self, persona):

        with self.connect() as connection:

            connection.execute("""
                INSERT INTO users (
                    user_id, name, persona_data, created_at
                )
                VALUES (?, ?, ?, ?)

                ON CONFLICT(user_id) DO UPDATE SET
                    name = excluded.name,
                    persona_data = excluded.persona_data
            """, (
                persona["user_id"],
                persona["name"],
                json.dumps(persona),
                datetime.now().isoformat()
            ))

        return True

    # Save a user's product interaction
    def save_interaction(self, user_id, result):

        with self.connect() as connection:

            user = connection.execute(
                "SELECT user_id FROM users WHERE user_id = ?",
                (user_id,)
            ).fetchone()

            if user is None:
                raise ValueError(
                    "User does not exist. Save the user first."
                )

            connection.execute("""
                INSERT INTO interactions (
                    user_id,
                    product_category,
                    product_price,
                    behaviour,
                    purchase_score,
                    purchase_likelihood,
                    interaction_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                result["product_category"],
                result["product_price"],
                result["behaviour"],
                result["purchase_intention_score"],
                result["purchase_likelihood"],
                datetime.now().isoformat()
            ))

        return True

    # Retrieve a user's profile
    def get_user(self, user_id):

        with self.connect() as connection:

            user = connection.execute("""
                SELECT * FROM users
                WHERE user_id = ?
            """, (user_id,)).fetchone()

        if user is None:
            return None

        return json.loads(user["persona_data"])

    # Retrieve all previous interactions
    def get_user_history(self, user_id):

        with self.connect() as connection:

            history = connection.execute("""
                SELECT * FROM interactions
                WHERE user_id = ?
                ORDER BY interaction_date DESC, interaction_id DESC
            """, (user_id,)).fetchall()

        return [dict(row) for row in history]

    # Generate a summary of the user's memory
    def get_memory_summary(self, user_id):

        persona = self.get_user(user_id)

        if persona is None:
            return None

        history = self.get_user_history(user_id)

        return {
            "user_id": user_id,
            "name": persona["name"],
            "interests": persona["interests"],
            "occupation": persona["occupation"],
            "location": persona["location"],
            "total_interactions": len(history),
            "previous_interactions": history
        }


# Test execution
if __name__ == "__main__":

    from modules.persona import PersonaGenerator
    from modules.behaviour import BehaviourAnalyzer

    generator = PersonaGenerator()
    analyzer = BehaviourAnalyzer()
    memory = UserMemory()

    # Fixed user ID for persistence testing
    user_id = "memory_test_001"

    # Retrieve existing user or create a new one
    user = memory.get_user(user_id)

    if user is None:

        user = generator.generate_persona()
        user["user_id"] = user_id

        memory.save_user(user)

        print("\nNew synthetic user created.")

    else:

        print("\nExisting synthetic user retrieved.")

    # Add sample interactions only during first run
    history = memory.get_user_history(user_id)

    if not history:

        products = [
            {"category": "Smartphone", "price": 15000},
            {"category": "Laptop", "price": 45000}
        ]

        for product in products:

            result = analyzer.predict_purchase_intention(
                user,
                product["price"],
                product["category"]
            )

            memory.save_interaction(user_id, result)

        print("Initial product interactions saved.")

    else:

        print("Previous interactions retrieved.")

    # Retrieve complete memory summary
    summary = memory.get_memory_summary(user_id)

    print("\n========== USER MEMORY ==========")

    print("User ID:", summary["user_id"])
    print("Name:", summary["name"])
    print("Occupation:", summary["occupation"])
    print("Interests:", summary["interests"])
    print("Location:", summary["location"])

    print("\nTotal Previous Interactions:",
          summary["total_interactions"])

    print("\n========== INTERACTION HISTORY ==========")

    for interaction in summary["previous_interactions"]:

        print("\nProduct:", interaction["product_category"])
        print("Price: ₹", interaction["product_price"])
        print("Behaviour:", interaction["behaviour"])
        print("Purchase Score:", interaction["purchase_score"])
        print("Likelihood:", interaction["purchase_likelihood"])
