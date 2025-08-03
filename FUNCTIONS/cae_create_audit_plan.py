import base64
from db_utils import get_db_connection
from flask import session, flash
from datetime import datetime



from FUNCTIONS.send_email_notifications import send_assigned_audit_plan_notification
from FUNCTIONS.it_support_add_new_user import link

def cae_create_new_audit_plan_and_Assign_to_Audit_managers(
    audit_plan_name,
    audit_year,
    audit_department,
    audit_due_date,
    audit_category,
    scope_of_work,
    audit_objectives,
    audit_managers,
    created_by_email
):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check for duplicates
        cursor.execute("SELECT 1 FROM Audit_Planning_Create_New_Plan WHERE Audit_Plan_Name = ?", (audit_plan_name,))
        if cursor.fetchone():
            return "duplicate"

        # Get full name of creator
        cursor.execute("SELECT FullNames FROM Audit_Planning_Register WHERE email = ?", (created_by_email,))
        created_by = cursor.fetchone()
        created_by = created_by[0] if created_by else created_by_email

        # Insert the audit plan
        cursor.execute("""
            INSERT INTO Audit_Planning_Create_New_Plan (
                Audit_Plan_Name,
                Audit_year,
                Audit_Department,
                Audit_Plan_Due_date,
                Audit_Plan_Category,
                Audit_Plan_Scope_of_Work,
                Audit_Plan_Objectives,
                Audit_Plan_Audit_Managers,
                
                created_by,
                created_at,
                Audit_Plan_Status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            audit_plan_name,
            audit_year,
            audit_department,
            audit_due_date,
            audit_category,
            scope_of_work,
            audit_objectives,
            audit_managers,
            created_by,
            datetime.now(),
            'Assigned to Audit Managers'
        ))

        conn.commit()

        # ✅ Split the concatenated string and send individual emails
        email_list = [email.strip() for email in audit_managers.split("||") if email.strip()]
        for recipient_email in email_list:
            send_assigned_audit_plan_notification(recipient_email, link)

        return "success"

    except Exception as e:
        print("Error inserting audit plan:", e)
        return "error"
    finally:
        conn.close()


def fetch_all_audit_plans():
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT 
                id,
                created_at,
                created_by,
                Audit_Plan_Name,
                Audit_Plan_Category,
                Audit_year,
                Audit_Department,
                Audit_Plan_Due_date,
                Audit_Plan_Audit_Managers,
                Audit_Plan_Scope_of_Work,
                Audit_Plan_Objectives,
                Audit_Plan_Risk_Level,
                Audit_Plan_Risk_Senior_Managers,
                [Audit_Plan_Risk_Junior-Managers],
                Audit_Plan_Status
            FROM Audit_Planning_Create_New_Plan
            ORDER BY created_at DESC
        """)

        columns = [col[0] for col in cursor.description]
        records = [dict(zip(columns, row)) for row in cursor.fetchall()]
        return records

    except Exception as e:
        print("Error fetching audit plans:", e)
        return []

    finally:
        conn.close()




