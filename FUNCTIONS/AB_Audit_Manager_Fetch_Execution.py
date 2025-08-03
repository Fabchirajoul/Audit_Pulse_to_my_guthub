
from db_utils import get_db_connection

def fetch_execution_plans_assigned_to_audit_manager(email):
    assigned_plans = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                [id],
                [Execution_Plan_Name],
                [Execution_Year],
                [Execution_Due_Date],
                [Execution_Plan_Status],
                [Execution_Plan_Managers]
            FROM [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan]
            ORDER BY [id] DESC
        """)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        for row in rows:
            record = dict(zip(columns, row))
            manager_emails = record.get('Execution_Plan_Managers', '')
            email_list = [e.strip().lower() for e in manager_emails.split('||') if e.strip()]
            if email.lower() in email_list:
                assigned_plans.append({
                    'id': record['id'],
                    'Execution_Plan_Name': record['Execution_Plan_Name'],
                    'Execution_Year': record['Execution_Year'],
                    'Execution_Due_Date': record['Execution_Due_Date'],
                    'Execution_Plan_Status': record['Execution_Plan_Status']
                })

    except Exception as e:
        print(f"Error fetching assigned execution plans: {e}")
    finally:
        if conn:
            conn.close()

    return assigned_plans

# Fetch execution plans by id
def fetch_execution_plan_by_id(execution_id):
    execution_record = None
    sub_categories_by_category = {}

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1) Fetch the main execution plan record
        cursor.execute("""
            SELECT TOP 1
                [Execution_Plan_Name],
                [Execution_Year],
                [Execution_Department],
                [Execution_Due_Date],
                [Execution_Main_Folder],
                [Execution_Plan_Scope],
                [Execution_Plan_Objectives]
            FROM [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan]
            WHERE id = ?
        """, (execution_id,))
        row = cursor.fetchone()

        if not row:
            return None, {}

        columns = [desc[0] for desc in cursor.description]
        execution_record = dict(zip(columns, row))

        # 2) Split the Execution_Main_Folder into a list
        main_folders = []
        raw = execution_record.get("Execution_Main_Folder") or ""
        for part in raw.split("||"):
            folder = part.strip()
            if folder:
                main_folders.append(folder)

        # 3) For each main folder, fetch its cascading options
        for folder in main_folders:
            sub_categories_by_category[folder] = fetch_execution_subfolder_options(folder)

    except Exception as e:
        print(f"Error fetching execution record by ID with sub categories: {e}")
    finally:
        if conn:
            conn.close()

    return execution_record, sub_categories_by_category




def fetch_execution_subfolder_options(main_folder):
    results = {
        'sub_folder_1': [],
        'sub_folder_2_by_sf1': {},
        'sub_folder_3_by_sf2': {}
    }

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch Sub Folder 1
        cursor.execute("""
            SELECT DISTINCT [Execution_SUb_Folder_1]
            FROM [AuditPlanningDatabase].[dbo].[Execution_SUb_Folders]
            WHERE [Main_Folder_Name] = ?
        """, (main_folder,))
        sf1_list = [row[0] for row in cursor.fetchall()]
        results['sub_folder_1'] = sf1_list

        # Fetch Sub Folder 2 by Sub Folder 1
        for sf1 in sf1_list:
            cursor.execute("""
                SELECT DISTINCT [Execution_SUb_Folder_2]
                FROM [AuditPlanningDatabase].[dbo].[Execution_SUb_Folders]
                WHERE [Main_Folder_Name] = ? AND [Execution_SUb_Folder_1] = ?
            """, (main_folder, sf1))
            results['sub_folder_2_by_sf1'][sf1] = [row[0] for row in cursor.fetchall()]

            # Fetch Sub Folder 3 by Sub Folder 2
            for sf2 in results['sub_folder_2_by_sf1'][sf1]:
                cursor.execute("""
                    SELECT DISTINCT [Execution_SUb_Folder_3]
                    FROM [AuditPlanningDatabase].[dbo].[Execution_SUb_Folders]
                    WHERE [Main_Folder_Name] = ? AND [Execution_SUb_Folder_1] = ? AND [Execution_SUb_Folder_2] = ?
                """, (main_folder, sf1, sf2))
                results['sub_folder_3_by_sf2'][sf2] = [row[0] for row in cursor.fetchall()]
    except Exception as e:
        print(f"Error fetching subfolders: {e}")
    finally:
        if conn:
            conn.close()

    return results


# Audit Manager Update execution plan
def update_execution_plan_reassignment(conn, execution_id, form_data, sub_categories_by_category):
    try:
        cursor = conn.cursor()

        execution_name = form_data.get('Execution_Plan_Name')
        execution_year = form_data.get('Execution_Year')
        due_date = form_data.get('Execution_Due_Date')
        scope = form_data.get('Execution_Plan_Scope')
        objectives = form_data.get('Execution_Plan_Objectives')

        main_folders = form_data.getlist('folders[]')
        sub_folder_1_list = []
        sub_folder_2_list = form_data.getlist('sub_folder_2[]')
        sub_folder_3_list = form_data.getlist('sub_folder_3[]')

        senior_emails = []
        junior_emails = []

        # Jinja uses loop.index (starts from 1), so we use range(1, N+1)
        for idx in range(1, len(main_folders) + 1):
            sub_folder_1_list.extend(form_data.getlist(f'sub_folder_1_{idx - 1}[]'))  # Still 0-indexed in name
            senior_emails.extend(form_data.getlist(f'senior_auditors_{idx}[]'))
            junior_emails.extend(form_data.getlist(f'junior_auditors_{idx}[]'))

        # Remove duplicates
        sub_folder_1_list = list(set(sub_folder_1_list))
        sub_folder_2_list = list(set(sub_folder_2_list))
        sub_folder_3_list = list(set(sub_folder_3_list))
        senior_emails = list(set(senior_emails))
        junior_emails = list(set(junior_emails))

        # Join to string
        main_folders_str = '||'.join(main_folders)
        sub_folder_1_str = '||'.join(sub_folder_1_list)
        sub_folder_2_str = '||'.join(sub_folder_2_list)
        sub_folder_3_str = '||'.join(sub_folder_3_list)
        senior_str = '||'.join(senior_emails)
        junior_str = '||'.join(junior_emails)

        update_query = """
        UPDATE [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan]
        SET
            Execution_Plan_Name = ?,
            Execution_Year = ?,
            Execution_Due_Date = ?,
            Execution_Main_Folder = ?,
            Execution_SUb_Folder_1 = ?,
            Execution_SUb_Folder_2 = ?,
            Execution_SUb_Folder_3 = ?,
            Execution_Plan_Senior_Managers = ?,
            [Execution_Plan_Junior-Managers] = ?,
            Execution_Plan_Scope = ?,
            Execution_Plan_Objectives = ?,
            Execution_Plan_Status = 'Re-Assigned to Senior and Junior Auditors'
        WHERE id = ?
        """

        cursor.execute(update_query, (
            execution_name,
            execution_year,
            due_date,
            main_folders_str,
            sub_folder_1_str,
            sub_folder_2_str,
            sub_folder_3_str,
            senior_str,
            junior_str,
            scope,
            objectives,
            execution_id
        ))

        conn.commit()
        return True
    except Exception as e:
        print("Update Error:", e)
        return False












