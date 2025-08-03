
from db_utils import get_db_connection

def fetch_reporting_plans_assigned_to_senior(email):
    assigned_plans = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                [id],
                [Reporting_Plan_Name],
                [Reporting_Year],
                [Reporting_Due_Date],
                [Reporting_Plan_Status],
                [Reporting_Plan_Senior_Managers]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
            ORDER BY [id] DESC
        """)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        for row in rows:
            record = dict(zip(columns, row))
            manager_emails = record.get('Reporting_Plan_Senior_Managers')

            # Safely handle None before split
            if manager_emails:
                email_list = [e.strip().lower() for e in manager_emails.split('||') if e.strip()]
            else:
                email_list = []

            if email.lower() in email_list:
                assigned_plans.append({
                    'id': record['id'],
                    'Reporting_Plan_Name': record['Reporting_Plan_Name'],
                    'Reporting_Year': record['Reporting_Year'],
                    'Reporting_Due_Date': record['Reporting_Due_Date'],
                    'Reporting_Plan_Status': record['Reporting_Plan_Status']
                })

    except Exception as e:
        print(f"Error fetching assigned reporting plans: {e}")
    finally:
        if conn:
            conn.close()

    return assigned_plans


# Senior Audit Manager view task by execution id
def senior_audit_manager_fetch_reporting_plan_by_id(reporting_id):
    reporting_record = {}
    aligned_folders = []
    carry_out_records = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Step 1: Fetch the reporting record by ID
        cursor.execute("""
            SELECT TOP 1
                [Reporting_Plan_Name],
                [Reporting_Year],
                [Reporting_Due_Date],
                [Reporting_Department],
                [Reporting_Main_Folder],
                [Reporting_SUb_Folder_1],
                [Reporting_SUb_Folder_2],
                [Reporting_SUb_Folder_3],
                [Reporting_Plan_Scope],
                [Reporting_Plan_Objectives],
                [Reporting_Plan_Senior_Managers],
                [Reporting_Plan_Junior-Managers],
                [Reporting_Plan_Status]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
            WHERE id = ?
        """, (reporting_id,))
        row = cursor.fetchone()

        if row:
            columns = [column[0] for column in cursor.description]
            reporting_record = dict(zip(columns, row))

        # Step 2: Extract split folders
        plan_name = reporting_record.get("Reporting_Plan_Name", "").strip()
        main_folders = [x.strip() for x in reporting_record.get("Reporting_Main_Folder", "").split("||") if x.strip()]
        sub_folder_1s = [x.strip() for x in reporting_record.get("Reporting_SUb_Folder_1", "").split("||") if x.strip()]
        sub_folder_2s = [x.strip() for x in reporting_record.get("Reporting_SUb_Folder_2", "").split("||") if x.strip()]
        sub_folder_3s = [x.strip() for x in reporting_record.get("Reporting_SUb_Folder_3", "").split("||") if x.strip()]

        # Step 3: Fetch aligned folder structure
        cursor.execute("""
            SELECT [Main_Folder_Name], [Reporting_SUb_Folder_1], [Reporting_SUb_Folder_2], [Reporting_SUb_Folder_3]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_SUb_Folders]
        """)
        rows = cursor.fetchall()

        for row in rows:
            main, sub1, sub2, sub3 = map(lambda x: x.strip(), row)
            if main in main_folders and sub1 in sub_folder_1s and sub2 in sub_folder_2s and sub3 in sub_folder_3s:
                aligned_folders.append({
                    "Main_Folder": main,
                    "Sub_Folder_1": sub1,
                    "Sub_Folder_2": sub2,
                    "Sub_Folder_3": sub3
                })

        # Step 4: Insert aligned folders into Carry Out table
        if reporting_record:
            # Remove previous entries
            cursor.execute("""
                DELETE FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
                WHERE Reporting_Plan_Name = ?
            """, (plan_name,))

            for folder in aligned_folders:
                cursor.execute("""
                    INSERT INTO [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out] (
                        Reporting_Plan_Name,
                        Reporting_Main_Folder,
                        Reporting_SUb_Folder_1,
                        Reporting_SUb_Folder_2,
                        Reporting_SUb_Folder_3,
                        Reporting_Plan_Folder_Status,
                        Reporting_Plan_Folder_Send_to_audit_Manager,
                        Reporting_Plan_Folder_Send_to_audit_CAE,
                        Reporting_Plan_Folder_Reviewed_by_Audit_Manager
                    )
                    VALUES (?, ?, ?, ?, ?, 'Pending', 'No', 'Pending', 'No')
                """, (
                    plan_name,
                    folder['Main_Folder'],
                    folder['Sub_Folder_1'],
                    folder['Sub_Folder_2'],
                    folder['Sub_Folder_3']
                ))

            conn.commit()

            # Step 5: Fetch carry out rows for display
            carry_out_records = fetch_reproting_plan_carry_out_by_name(plan_name)

    except Exception as e:
        print("Error in senior_audit_manager_fetch_reporting_plan_by_id:", e)

    finally:
        if conn:
            conn.close()

    return reporting_record, aligned_folders, carry_out_records







# Fetching records based on reproting plan name
def fetch_reproting_plan_carry_out_by_name(plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                [id],
                [Reporting_Plan_Name],
                [Reporting_Main_Folder],
                [Reporting_SUb_Folder_1],
                [Reporting_SUb_Folder_2],
                [Reporting_SUb_Folder_3],
                [Reporting_Plan_Name_comment],
                [Reporting_Plan_Folder_Status],
                [Reporting_Plan_Folder_Send_to_audit_Manager],
                [Reporting_Plan_Folder_Send_to_audit_CAE],
                [Reporting_Plan_Folder_Reviewed_by_Audit_Manager]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE [Reporting_Plan_Name] = ?
        """, (plan_name,))

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]
        results = [dict(zip(columns, row)) for row in rows]

        return results

    except Exception as e:
        print("Error in fetch_reprting_plan_carry_out_by_name:", e)
        return []

    finally:
        if conn:
            conn.close()




 # Fetching sub folder 3 based on audit name and their cateory to go and upload
def fetch_reporting_carry_out_record(plan_name, main_folder, sub_folder_1, sub_folder_2):
    record = {}
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT *
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE Reporting_Plan_Name = ?
              AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ?
              AND Reporting_SUb_Folder_2 = ?
        """, (plan_name, main_folder, sub_folder_1, sub_folder_2))

        row = cursor.fetchone()
        if row:
            columns = [column[0] for column in cursor.description]
            record = dict(zip(columns, row))

    except Exception as e:
        print("Error in fetch_reproting_carry_out_record:", e)
    finally:
        if conn:
            conn.close()

    return record





# Helper function to get sub folder 3
def fetch_reproting_sub_folder_3_by_sub_folder_2(plan_name, main_folder, sub_folder_1, sub_folder_2):
    results = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT Reporting_SUb_Folder_3
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE Reporting_Plan_Name = ?
              AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ?
              AND Reporting_SUb_Folder_2 = ?
              AND Reporting_SUb_Folder_3 IS NOT NULL
              AND Reporting_SUb_Folder_3 <> ''
        """, (plan_name, main_folder, sub_folder_1, sub_folder_2))

        rows = cursor.fetchall()
        for row in rows:
            raw = row[0]
            if raw:
                results.extend([x.strip() for x in raw.split("||") if x.strip()])
    except Exception as e:
        print("Error in fetch_reproting_sub_folder_3_by_sub_folder_2:", e)
    finally:
        if conn:
            conn.close()
    return sorted(set(results))





# The actuall uploading of the documents
def update_or_insert_reporting_document(plan_name, main, sub1, sub2, sub3, file_data):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if the record exists
        cursor.execute("""
            SELECT id FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE Reporting_Plan_Name = ? AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ? AND Reporting_SUb_Folder_2 = ? AND Reporting_SUb_Folder_3 = ?
        """, (plan_name, main, sub1, sub2, sub3))
        existing = cursor.fetchone()

        if existing:
            record_id = existing[0]
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
                SET Reporting_Plan_Uploaded_Document = ?
                WHERE id = ?
            """, (file_data, record_id))
        else:
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
                (Reporting_Plan_Name, Reporting_Main_Folder, Reporting_SUb_Folder_1,
                 Reporting_SUb_Folder_2, Reporting_SUb_Folder_3, Reporting_Plan_Uploaded_Document,
                 Reporting_Plan_Folder_Status)
                VALUES (?, ?, ?, ?, ?, ?, 'Pending')
            """, (plan_name, main, sub1, sub2, sub3, file_data))

        # Now determine folder status correctly

        # Count how many sub3s exist
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE Reporting_Plan_Name = ? AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ? AND Reporting_SUb_Folder_2 = ?
        """, (plan_name, main, sub1, sub2))
        total_count = cursor.fetchone()[0]

        # Count how many sub3s have uploaded files (not null or empty)
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE Reporting_Plan_Name = ? AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ? AND Reporting_SUb_Folder_2 = ?
              AND Reporting_Plan_Uploaded_Document IS NOT NULL
        """, (plan_name, main, sub1, sub2))
        uploaded_count = cursor.fetchone()[0]

        # Decide status
        new_status = 'Performed' if uploaded_count == total_count else 'Started'

        # Update status for all sub3s in the group
        cursor.execute("""
            UPDATE [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            SET Reporting_Plan_Folder_Status = ?
            WHERE Reporting_Plan_Name = ? AND Reporting_Main_Folder = ?
              AND Reporting_SUb_Folder_1 = ? AND Reporting_SUb_Folder_2 = ?
        """, (new_status, plan_name, main, sub1, sub2))

        conn.commit()
        return True

    except Exception as e:
        print("Database error:", e)
        return False

    finally:
        if conn:
            conn.close()





def fetch_uploaded_reporting_documents(plan_name, main, sub1, sub2):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                [id],
                [Reporting_Plan_Name],
                [Reporting_Main_Folder],
                [Reporting_SUb_Folder_1],
                [Reporting_SUb_Folder_2],
                [Reporting_SUb_Folder_3],
                [Reporting_Plan_Uploaded_Document],
                [Reporting_Plan_Name_comment]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan_Carry_Out]
            WHERE [Reporting_Plan_Name] = ? 
              AND [Reporting_Main_Folder] = ?
              AND [Reporting_SUb_Folder_1] = ?
              AND [Reporting_SUb_Folder_2] = ?
              AND [Reporting_Plan_Uploaded_Document] IS NOT NULL
              AND LEN([Reporting_Plan_Uploaded_Document]) > 0
            ORDER BY id DESC
        """, (plan_name, main, sub1, sub2))

        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    except Exception as e:
        print("Error fetching reporting documents preview:", e)
        return []
    finally:
        if conn:
            conn.close()









