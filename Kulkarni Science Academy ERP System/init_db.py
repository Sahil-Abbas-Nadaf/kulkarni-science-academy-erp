"""
Database Initialization Script
Initializes roles and other base data
"""
from dotenv import load_dotenv
load_dotenv()
from db import get_connection

def init_roles():
    conn = get_connection()
    cur = conn.cursor()
    
    # Keep in sync with PERMISSIONS_MATRIX.md
    roles = [
        {
            "name": "admin",
            "view_student": True,
            "add_student": False,
            "delete_student": False,
            "change_user_role": False,
            "add_marks": False,
            "view_activity_log": True,
            "create_application": False,
            "approve_application": True,
        },
        {
            "name": "auditor",
            "view_student": True,
            "add_student": False,
            "delete_student": False,
            "change_user_role": False,
            "add_marks": False,
            "view_activity_log": True,
            "create_application": False,
            "approve_application": False,
        },
        {
            "name": "clerk",
            "view_student": True,
            "add_student": True,
            "delete_student": True,
            "change_user_role": False,
            "add_marks": True,
            "view_activity_log": True,
            "create_application": False,
            "approve_application": False,
        },
        {
            "name": "student",
            "view_student": False,
            "add_student": False,
            "delete_student": False,
            "change_user_role": False,
            "add_marks": False,
            "view_activity_log": False,
            "create_application": False,
            "approve_application": False,
        },
        {
            "name": "superadmin",
            "view_student": False,
            "add_student": False,
            "delete_student": False,
            "change_user_role": True,
            "add_marks": False,
            "view_activity_log": True,
            "create_application": False,
            "approve_application": True,
        },
    ]
    
    try:
        for role in roles:
            cur.execute(
                """
                INSERT INTO roles_master (
                    name,
                    view_student,
                    add_student,
                    delete_student,
                    change_user_role,
                    add_marks,
                    view_activity_log,
                    create_application,
                    approve_application
                ) VALUES (
                    %(name)s,
                    %(view_student)s,
                    %(add_student)s,
                    %(delete_student)s,
                    %(change_user_role)s,
                    %(add_marks)s,
                    %(view_activity_log)s,
                    %(create_application)s,
                    %(approve_application)s
                )
                ON CONFLICT (name) DO UPDATE SET
                    view_student = EXCLUDED.view_student,
                    add_student = EXCLUDED.add_student,
                    delete_student = EXCLUDED.delete_student,
                    change_user_role = EXCLUDED.change_user_role,
                    add_marks = EXCLUDED.add_marks,
                    view_activity_log = EXCLUDED.view_activity_log,
                    create_application = EXCLUDED.create_application,
                    approve_application = EXCLUDED.approve_application,
                    updated_at = CURRENT_TIMESTAMP
                """,
                role,
            )
            print(f"✅ Upserted role: {role['name']}")
        
        conn.commit()
        print("\n✅ Roles initialized successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error initializing roles: {e}")
    finally:
        cur.close()

if __name__ == "__main__":
    init_roles()
