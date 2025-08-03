from datetime import datetime
from db_utils import get_db_connection  # Ensure this is correctly imported
from flask import request, session





def senior_auditor_business_process():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        initiate_at = datetime.now()

        audit_plan_name = request.form.get('Audit_Plan_Name')
        document_title = request.form.get('minute_titlet')

        uploaded_file = request.files.get('file')
        file_data = uploaded_file.read() if uploaded_file else None
        original_filename = uploaded_file.filename if uploaded_file else None

        # Step 1: Check if record exists using COUNT
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Processes]
            WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Business_Processes_Upload_Document_Title] = ?
        """, (audit_plan_name, document_title))
        count = cursor.fetchone()[0]

        if count > 0:
            # Step 2: Fetch ID for update
            cursor.execute("""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Processes]
                WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Business_Processes_Upload_Document_Title] = ?
            """, (audit_plan_name, document_title))
            existing_id = cursor.fetchone()[0]

            # Step 3: Update existing record
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Processes]
                SET
                    [Audit_Plan_Name_carried_out_by] = ?,
                    [Audit_Planning_Business_Processes_Document_Upload] = ?,
                    [Audit_Planning_Business_Processes_Document_Upload_original_filename] = ?,
                    [initiate_at] = ?
                WHERE id = ?
            """, (
                email,
                file_data,
                original_filename,
                initiate_at,
                existing_id
            ))
        else:
            # Step 4: Insert new record
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Processes] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Business_Processes_Upload_Document_Title],
                    [Audit_Planning_Business_Processes_Document_Upload],
                    [Audit_Planning_Business_Processes_Document_Upload_original_filename],
                    [Audit_Planning_Business_Processes_Reviewed_by_senior_auditor],
                    [Audit_Planning_Business_Processes_Reviewed_by_audit_manager]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Business Process',
                document_title,
                file_data,
                original_filename,
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating business process document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
