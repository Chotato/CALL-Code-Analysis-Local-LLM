import json
import os
import sqlite3
from typing import Any

DB_PATH = os.path.join(os.path.dirname(__file__), "problems.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS problems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            description TEXT NOT NULL,
            constraints TEXT NOT NULL,
            expected_time_complexity TEXT NOT NULL,
            expected_space_complexity TEXT NOT NULL,
            optimal_solution TEXT NOT NULL,
            test_cases TEXT NOT NULL
        )
        """
    )

    cur.execute("SELECT COUNT(*) FROM problems")
    if cur.fetchone()[0] == 0:
        seed_problems = [
            {
                "slug": "two-sum",
                "title": "Two Sum",
                "difficulty": "Easy",
                "description": (
                    "Given an array of integers nums (read as space-separated on line 1) and an integer target "
                    "(on line 2), print the 0-based indices of the two numbers that add up to target, "
                    "separated by a space.\n\n"
                    "Example:\n"
                    "Input:\n"
                    "2 7 11 15\n"
                    "9\n\n"
                    "Output:\n"
                    "0 1"
                ),
                "constraints": "2 <= nums.length <= 10^4; -10^9 <= nums[i] <= 10^9; exactly one valid answer exists.",
                "expected_time_complexity": "O(n)",
                "expected_space_complexity": "O(n)",
                "optimal_solution": (
                    "def two_sum(nums, target):\n"
                    "    seen = {}\n"
                    "    for i, x in enumerate(nums):\n"
                    "        if target - x in seen:\n"
                    "            return [seen[target - x], i]\n"
                    "        seen[x] = i"
                ),
                "test_cases": json.dumps([
                    {"input": "2 7 11 15\n9\n", "expected_output": "0 1"},
                    {"input": "3 2 4\n6\n", "expected_output": "1 2"},
                    {"input": "3 3\n6\n", "expected_output": "0 1"},
                ]),
            },
            {
                "slug": "valid-parentheses",
                "title": "Valid Parentheses",
                "difficulty": "Easy",
                "description": (
                    "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', "
                    "print true if the input string is valid, or false otherwise.\n\n"
                    "Example:\n"
                    "Input:\n"
                    "()[]{}\n\n"
                    "Output:\n"
                    "true"
                ),
                "constraints": "1 <= s.length <= 10^4; s consists of parentheses only.",
                "expected_time_complexity": "O(n)",
                "expected_space_complexity": "O(n)",
                "optimal_solution": (
                    "def is_valid(s):\n"
                    "    stack = []\n"
                    "    pairs = {')': '(', '}': '{', ']': '['}\n"
                    "    for ch in s:\n"
                    "        if ch in pairs:\n"
                    "            if not stack or stack.pop() != pairs[ch]:\n"
                    "                return False\n"
                    "        else:\n"
                    "            stack.append(ch)\n"
                    "    return not stack"
                ),
                "test_cases": json.dumps([
                    {"input": "()\n", "expected_output": "true"},
                    {"input": "()[]{}\n", "expected_output": "true"},
                    {"input": "(]\n", "expected_output": "false"},
                ]),
            },
        ]
        for p in seed_problems:
            cur.execute(
                """
                INSERT INTO problems (
                    slug, title, difficulty, description, constraints,
                    expected_time_complexity, expected_space_complexity,
                    optimal_solution, test_cases
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p["slug"], p["title"], p["difficulty"], p["description"],
                    p["constraints"], p["expected_time_complexity"],
                    p["expected_space_complexity"], p["optimal_solution"], p["test_cases"],
                ),
            )
    conn.commit()
    conn.close()


def list_problems() -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT id, slug, title, difficulty FROM problems").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_problem(problem_id: int) -> dict[str, Any] | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM problems WHERE id = ?", (problem_id,)).fetchone()
    conn.close()
    if not row:
        return None
    data = dict(row)
    data["test_cases"] = json.loads(data["test_cases"])
    return data
