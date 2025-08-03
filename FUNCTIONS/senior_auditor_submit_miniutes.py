from datetime import datetime
from db_utils import get_db_connection  # Ensure this is correctly imported
from flask import request, session





def senior_auditor_Committee_Meeting_Minutes():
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
        # cursor.execute("""
        #     SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #     WHERE [Audit_Plan_Name] = ? 
        # """, (audit_plan_name))
        # count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Committee_Meeting_Minutes_Document_Upload] = ?,
        #             [Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Committee_Meeting_Minutes_Upload_Document_Title],
                    [Audit_Planning_Committee_Meeting_Minutes_Document_Upload],
                    [Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename],
                    [Audit_Planning_Committee_Meeting_Minutes_Reviewed_by_senior_auditor],
                    [Audit_Planning_Committee_Meeting_Minutes_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Committee Meeting Minutes',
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
        print("Error inserting or updating committee meeting minutes:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def senior_auditor_Fraud_Reports_and_Whistle_Blowing():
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
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing]
            WHERE [Audit_Plan_Name] = ? 
        """, (audit_plan_name))
        count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload] = ?,
        #             [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Upload_Document_Title],
                    [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload],
                    [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload_original_filename],
                    [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Reviewed_by_senior_auditor],
                    [Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Fraud Reports and Whistle Blowing',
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
        print("Error inserting or updating fraud reports and whistle blowing document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def senior_auditor_Policies():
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
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies]
            WHERE [Audit_Plan_Name] = ? 
        """, (audit_plan_name))
        count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Policies_Document_Upload] = ?,
        #             [Audit_Planning_Policies_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Policies_Upload_Document_Title],
                    [Audit_Planning_Policies_Document_Upload],
                    [Audit_Planning_Policies_Document_Upload_original_filename],
                    [Audit_Planning_Policies_Reviewed_by_senior_auditor],
                    [Audit_Planning_Policies_Reviewed_by_audit_manager],
                        [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Policies',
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
        print("Error inserting or updating policies document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



def senior_auditor_Prior_Year_Annual_Financial_Statements():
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
        # cursor.execute("""
        #     SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements]
        #     WHERE [Audit_Plan_Name] = ? 
        # """, (audit_plan_name))
        # count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload] = ?,
        #             [Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Prior_Year_Annual_Financial_Statements_Upload_Document_Title],
                    [Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload],
                    [Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload_original_filename],
                    [Audit_Planning_Prior_Year_Annual_Financial_Statements_Reviewed_by_senior_auditor],
                    [Audit_Planning_Prior_Year_Annual_Financial_Statements_Reviewed_by_audit_manager],
                        [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Prior Year Annual Financial Statements',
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
        print("Error inserting or updating Prior Year AFS document:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



def senior_auditor_Strategic_Documents():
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
        # cursor.execute("""
        #     SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents]
        #     WHERE [Audit_Plan_Name] = ? 
        # """, (audit_plan_name))
        # count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Strategic_Documents_Document_Upload] = ?,
        #             [Audit_Planning_Strategic_Documents_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Strategic_Documents_Upload_Document_Title],
                    [Audit_Planning_Strategic_Documents_Document_Upload],
                    [Audit_Planning_Strategic_Documents_Document_Upload_original_filename],
                    [Audit_Planning_Strategic_Documents_Reviewed_by_senior_auditor],
                    [Audit_Planning_Strategic_Documents_Reviewed_by_audit_manager],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Minutes and Reports',
                'Strategic Documents',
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
        print("Error inserting or updating strategic documents:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()



def fetch_committee_minutes_and_report(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Committee_Meeting_Minutes_Upload_Document_Title AS Document_Title,
                Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename AS Original_Filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        print("Error fetching committee minutes:", e)
        return []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()





def fetch_fradu_reports_and_whitel_blowing(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Upload_Document_Title AS Document_Title,
                Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload_original_filename AS Original_Filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        print("Error fetching fraud reports:", e)
        return []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def fetch_policies(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Policies_Upload_Document_Title AS Document_Title,
                Audit_Planning_Policies_Document_Upload_original_filename AS Original_Filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        print("Error fetching policies:", e)
        return []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def fetch_prior_year_end_financial_statements(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Prior_Year_Annual_Financial_Statements_Upload_Document_Title AS Document_Title,
                Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload_original_filename AS Original_Filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        print("Error fetching prior year end statements:", e)
        return []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

def fetch_strategic_documents(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Strategic_Documents_Upload_Document_Title AS Document_Title,
                Audit_Planning_Strategic_Documents_Document_Upload_original_filename AS Original_Filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        print("Error fetching strategic documents:", e)
        return []
    finally:
        if cursor: cursor.close()
        if conn: conn.close()


