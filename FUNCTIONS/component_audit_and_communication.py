from datetime import datetime
from db_utils import get_db_connection  # Ensure this is correctly imported
from flask import request, session

def senior_auditor_component_audit_planning_and_communication_Audit_Team():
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
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team]
            WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
        """, (audit_plan_name, document_title))
        count = cursor.fetchone()[0]

        if count > 0:
            # Step 2: Fetch ID for update
            cursor.execute("""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team]
                WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
            """, (audit_plan_name, document_title))
            existing_id = cursor.fetchone()[0]

            # Step 3: Update existing record
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team]
                SET
                    [Audit_Plan_Name_carried_out_by] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename] = ?,
                    [initiate_at] = ?,
                    [Audit_Plan_Sub_Category_Status] = ?
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE id = ?
            """, (
                email,
                file_data,
                original_filename,
                initiate_at,
                existing_id,
                'Performed',
                'No',
                'No'
            ))
        else:
            # Step 4: Insert new record
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Component Audit Planning and Communication',
                'Audit Team',
                document_title,
                file_data,
                original_filename,
                'No',
                'No',
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating audit planning and communication document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
            

def senior_auditor_component_audit_planning_and_communication_Engagement_Letters():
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
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters]
            WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
        """, (audit_plan_name, document_title))
        count = cursor.fetchone()[0]

        if count > 0:
            # Step 2: Fetch ID for update
            cursor.execute("""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters]
                WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
            """, (audit_plan_name, document_title))
            existing_id = cursor.fetchone()[0]

            # Step 3: Update existing record
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters]
                SET
                    [Audit_Plan_Name_carried_out_by] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename] = ?,
                    [initiate_at] = ?,
                    [Audit_Plan_Sub_Category_Status] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE id = ?
            """, (
                email,
                file_data,
                original_filename,
                initiate_at,
                existing_id,
                'Performed',
                'No',
                'No'
            ))
        else:
            # Step 4: Insert new record
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Component Audit Planning and Communication',
                'Engagement Letters',
                document_title,
                file_data,
                original_filename,
                'No',
                'No',
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating audit planning and communication document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
            
            
def senior_auditor_component_audit_planning_and_communication_Minutes_of_Meetings():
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
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings]
            WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
        """, (audit_plan_name, document_title))
        count = cursor.fetchone()[0]

        if count > 0:
            # Step 2: Fetch ID for update
            cursor.execute("""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings]
                WHERE [Audit_Plan_Name] = ? AND [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title] = ?
            """, (audit_plan_name, document_title))
            existing_id = cursor.fetchone()[0]

            # Step 3: Update existing record
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings]
                SET
                    [Audit_Plan_Name_carried_out_by] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload] = ?,
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename] = ?,
                    [initiate_at] = ?,
                    [Audit_Plan_Sub_Category_Status] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE id = ?
            """, (
               email,
                file_data,
                original_filename,
                initiate_at,
                'Performed',
                'No',
                'No',
                existing_id 
            ))
        else:
            # Step 4: Insert new record
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor],
                    [Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Component Audit Planning and Communication',
                'Minutes of Meetings',
                document_title,
                file_data,
                original_filename,
                'No',
                'No',
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating audit planning and communication document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
