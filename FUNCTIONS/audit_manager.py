
import base64
from db_utils import get_db_connection
from flask import session, flash
from datetime import datetime
import re

def fetch_audits_assigned_to_email(email):
    
    assigned_audits = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch records where the email appears in the delimited string
        cursor.execute("""
            SELECT TOP 1000
                [id], [created_at], [created_by], [Audit_Plan_Name],
                [Audit_Plan_Category], [Audit_year], [Audit_Department],
                [Audit_Plan_Due_date], [Audit_Plan_Audit_Managers],
                [Audit_Plan_Scope_of_Work], [Audit_Plan_Objectives],
                [Audit_Plan_Risk_Level], [Audit_Plan_Risk_Senior_Managers],
                [Audit_Plan_Risk_Junior-Managers], [Audit_Plan_Status]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            ORDER BY [created_at] DESC
        """)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        for row in rows:
            record = dict(zip(columns, row))
            managers = [e.strip().lower() for e in record['Audit_Plan_Audit_Managers'].split('||')]
            if email.lower() in managers:
                assigned_audits.append(record)

    except Exception as e:
        print(f"Error fetching audits: {e}")
    finally:
        if conn:
            conn.close()

    return assigned_audits

def fetch_audit_by_id(audit_id):
    audit_record = None
    sub_categories_by_category = {}

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch the main audit plan record
        cursor.execute("""
            SELECT TOP 1
                [Audit_Plan_Name],
                [Audit_year],
                [Audit_Department],
                [Audit_Plan_Due_date],
                [Audit_Plan_Category],
                [Audit_Plan_Scope_of_Work],
                [Audit_Plan_Objectives]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE id = ?
        """, (audit_id,))
        row = cursor.fetchone()

        if row:
            columns = [desc[0] for desc in cursor.description]
            audit_record = dict(zip(columns, row))

            # Extract and loop categories
            categories = audit_record["Audit_Plan_Category"].split("||") if audit_record["Audit_Plan_Category"] else []

            for category in categories:
                cleaned_category = category.strip()
                cursor.execute("""
                    SELECT DISTINCT [sub_folder_template]
                    FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items]
                    WHERE [sub_folder_name] = ?
                """, (cleaned_category,))
                sub_templates = [row[0] for row in cursor.fetchall()]
                sub_categories_by_category[cleaned_category] = sub_templates

    except Exception as e:
        print(f"Error fetching audit record by ID with sub categories: {e}")
    finally:
        if conn:
            conn.close()

    return audit_record, sub_categories_by_category



from FUNCTIONS.send_email_notifications import send_assigned_audit_plan_notification
from FUNCTIONS.it_support_add_new_user import link
 
def extract_emails_from_assignment_string(assignment_str):
    """Extracts all valid email addresses from a concatenated assignment string."""
    if not assignment_str:
        return []
    return re.findall(r"[\w\.-]+@[\w\.-]+", assignment_str)


def update_audit_plan_submission(
    audit_plan_name, due_date, scope, objectives,
    senior_manager_email, senior_assignment_str, junior_assignment_str
):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Update the audit plan with provided data
        cursor.execute("""
            UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            SET 
                [Audit_Plan_Due_date] = ?,
                [Audit_Plan_Scope_of_Work] = ?,
                [Audit_Plan_Objectives] = ?,
                [Audit_Plan_Status] = 'Assigned to Senior and Junior Auditors',
                [Audit_Plan_Risk_Senior_Managers] = ?,
                [Audit_Plan_Risk_Junior-Managers] = ?
            WHERE [Audit_Plan_Name] = ?
        """, (
            due_date,
            scope,
            objectives,
            senior_assignment_str,
            junior_assignment_str,
            audit_plan_name
        ))

        conn.commit()

        # Extract emails from assignment strings
        senior_emails = extract_emails_from_assignment_string(senior_assignment_str)
        junior_emails = extract_emails_from_assignment_string(junior_assignment_str)

        # Combine and deduplicate email list
        all_emails = set(senior_emails + junior_emails)

        # Notify each auditor
        for email in all_emails:
            send_assigned_audit_plan_notification(email, link)

        return True

    except Exception as e:
        print(f"Error updating audit plan: {e}")
        return False

    finally:
        if conn:
            conn.close()







