"""
Create a demo SQLite database with sample data.
Run this once before starting the MCP server.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.db")


def create_demo_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Employees table
    c.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL,
            salary REAL,
            hire_date TEXT
        )
    """)

    # Projects table
    c.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT NOT NULL,
            lead_id INTEGER,
            budget REAL,
            deadline TEXT,
            FOREIGN KEY (lead_id) REFERENCES employees(id)
        )
    """)

    # Tasks table
    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            project_id INTEGER,
            assigned_to INTEGER,
            status TEXT DEFAULT 'pending',
            priority TEXT DEFAULT 'medium',
            FOREIGN KEY (project_id) REFERENCES projects(id),
            FOREIGN KEY (assigned_to) REFERENCES employees(id)
        )
    """)

    # Insert sample data
    employees = [
        ("Alice Johnson", "Engineering", "Senior Developer", 120000, "2022-03-15"),
        ("Bob Smith", "Engineering", "Junior Developer", 75000, "2023-07-01"),
        ("Carol Lee", "Design", "UX Designer", 95000, "2022-11-10"),
        ("David Brown", "Marketing", "Marketing Manager", 105000, "2021-06-20"),
        ("Eve Davis", "Engineering", "Tech Lead", 140000, "2020-01-08"),
        ("Frank Wilson", "Design", "UI Designer", 88000, "2023-02-14"),
        ("Grace Kim", "Marketing", "Content Writer", 65000, "2024-01-05"),
        ("Hank Miller", "Engineering", "DevOps Engineer", 115000, "2022-09-30"),
    ]

    projects = [
        ("Website Redesign", "active", 3, 50000, "2026-09-01"),
        ("Mobile App v2", "active", 5, 120000, "2026-12-15"),
        ("Marketing Campaign Q3", "planning", 4, 30000, "2026-08-30"),
        ("Internal Dashboard", "completed", 1, 25000, "2026-05-01"),
    ]

    tasks = [
        ("Design new homepage", 1, 3, "in_progress", "high"),
        ("Implement auth flow", 2, 1, "in_progress", "high"),
        ("Write API docs", 2, 2, "pending", "medium"),
        ("Create ad creatives", 3, 6, "pending", "medium"),
        ("Write blog posts", 3, 7, "in_progress", "low"),
        ("Set up CI/CD pipeline", 2, 8, "completed", "high"),
        ("User testing sessions", 1, 3, "pending", "medium"),
        ("Performance optimization", 4, 5, "completed", "high"),
    ]

    c.execute("DELETE FROM tasks")
    c.execute("DELETE FROM projects")
    c.execute("DELETE FROM employees")

    c.executemany("INSERT INTO employees (name, department, role, salary, hire_date) VALUES (?, ?, ?, ?, ?)", employees)
    c.executemany("INSERT INTO projects (name, status, lead_id, budget, deadline) VALUES (?, ?, ?, ?, ?)", projects)
    c.executemany("INSERT INTO tasks (title, project_id, assigned_to, status, priority) VALUES (?, ?, ?, ?, ?)", tasks)

    conn.commit()
    conn.close()
    print(f"Demo database created at: {DB_PATH}")
    print(f"  - {len(employees)} employees")
    print(f"  - {len(projects)} projects")
    print(f"  - {len(tasks)} tasks")


if __name__ == "__main__":
    create_demo_db()
