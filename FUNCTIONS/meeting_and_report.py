import pyodbc
from db_utils import get_db_connection

from datetime import datetime

def fetch_meeting_reports_by_type(report_type):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                pd.id,
                pd.[created_at],
                reg.[FullNames] AS uploaded_by,
                pd.[sub_folder_name],
                pd.[sub_folder_template],
                pd.[Document_title],
                pd.[sub_folder_template_document_upload]
            FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items] AS pd
            JOIN [AuditPlanningDatabase].[dbo].[Audit_Planning_Register] AS reg
                ON pd.uploaded_by = reg.email
            WHERE 
                pd.[sub_folder_name] = ? 
                AND pd.[sub_folder_template] = ?
                AND pd.[Document_title] IS NOT NULL
            ORDER BY pd.created_at DESC
        """, ('Minutes and Reports', report_type))

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    except Exception as e:
        print(f"Error fetching reports: {e}")
        return []

    finally:
        if conn:
            conn.close()







def insert_meeting_report(title, category, uploaded_file, user_email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch full name from Audit_Planning_Register
        cursor.execute("SELECT FullNames FROM Audit_Planning_Register WHERE email = ?", (user_email,))
        result = cursor.fetchone()
        full_name = result[0] if result else user_email

        # Read file binary if file is provided and is a PDF
        if uploaded_file and uploaded_file.filename.endswith('.pdf'):
            pdf_data = uploaded_file.read()
        else:
            pdf_data = None

        cursor.execute("""
            INSERT INTO Audit_Planning_Meeting_and_Reports (
                meeting_report_title,
                created_at,
                uploaded_by,
                meeting_report_type,
                minutes_of_meeting_document
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            datetime.now(),
            full_name,
            category,
            pdf_data
        ))
        conn.commit()
        return True

    except Exception as e:
        print(f"Error inserting meeting report: {e}")
        return False

    finally:
        if conn:
            conn.close()



