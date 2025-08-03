import pyodbc
from db_utils import get_db_connection
from flask import flash

def update_user_password(email, new_password, confirm_password):
    if not all([email, new_password, confirm_password]):
        flash("All fields are required.", "danger")
        return False

    if new_password != confirm_password:
        flash("Passwords do not match.", "danger")
        return False

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if email exists
        cursor.execute("""
            SELECT email FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Login]
            WHERE email = ?
        """, (email,))
        result = cursor.fetchone()

        if not result:
            flash("No such email. Consider registering the user.", "warning")
            return False

        # Update the password
        cursor.execute("""
            UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Login]
            SET password = ?
            WHERE email = ?
        """, (new_password, email))
        conn.commit()
        flash("Password updated successfully.", "success")
        return True

    except Exception as e:
        flash(f"Failed to update password: {str(e)}", "danger")
        return False

    finally:
        if conn:
            conn.close()


