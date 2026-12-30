#!/usr/bin/env python3
"""Set a user's role by email.

Usage:
  python set_user_role.py --email you@example.com --role superadmin

Notes:
- Requires roles to exist in roles_master (run init_db.py first).
- Keeps students_master in sync:
  - role == 'student'   -> ensures a students_master row exists
  - role != 'student'   -> removes any students_master row for that user
"""

from __future__ import annotations

import argparse
import os
import sys

import psycopg2
from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Set a user's role by email")
    parser.add_argument("--email", required=True, help="User email to update")
    parser.add_argument(
        "--role",
        required=True,
        help="Role name (e.g., student, clerk, auditor, admin, superadmin)",
    )
    return parser.parse_args()


def main() -> int:
    load_dotenv()

    db_name = os.getenv("DB_DATABASE")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")

    if not db_name or not db_user or not db_password:
        print("[ENV] Missing DB_DATABASE / DB_USER / DB_PASSWORD in .env")
        return 1

    args = parse_args()
    email = args.email.strip().lower()
    role = args.role.strip().lower()

    try:
        conn = psycopg2.connect(
            database=db_name,
            user=db_user,
            password=db_password,
            host=db_host,
            port=db_port,
            connect_timeout=5,
        )
        cur = conn.cursor()

        # Find user
        cur.execute("SELECT id FROM users_master WHERE email = %s", (email,))
        user_row = cur.fetchone()
        if not user_row:
            print(f"❌ User not found: {email}")
            return 1
        user_id = user_row[0]

        # Find role
        cur.execute("SELECT id FROM roles_master WHERE name = %s", (role,))
        role_row = cur.fetchone()
        if not role_row:
            print(f"❌ Role not found in roles_master: {role}")
            print("   Run: python init_db.py")
            return 1
        role_id = role_row[0]

        # Update role_id
        cur.execute(
            "UPDATE users_master SET role_id = %s, updated_at = NOW() WHERE id = %s",
            (role_id, user_id),
        )

        # Sync students_master
        if role == "student":
            cur.execute("SELECT 1 FROM students_master WHERE user_id = %s", (user_id,))
            if not cur.fetchone():
                cur.execute(
                    "INSERT INTO students_master (user_id, current_status) VALUES (%s, %s)",
                    (user_id, "active"),
                )
        else:
            cur.execute("DELETE FROM students_master WHERE user_id = %s", (user_id,))

        conn.commit()

        print("✅ Updated user role")
        print(f"   Email: {email}")
        print(f"   Role:  {role}")
        return 0

    except Exception as e:
        try:
            if "conn" in locals() and conn:
                conn.rollback()
        except Exception:
            pass
        print(f"❌ Error: {e}")
        return 1

    finally:
        try:
            if "cur" in locals() and cur:
                cur.close()
        except Exception:
            pass
        try:
            if "conn" in locals() and conn:
                conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
