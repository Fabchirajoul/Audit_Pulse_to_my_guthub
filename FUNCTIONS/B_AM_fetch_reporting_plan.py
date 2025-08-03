
from db_utils import get_db_connection

def fetch_reporting_plans_assigned_to_audit_manager(email):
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
                [Reporting_Plan_Managers]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
            ORDER BY [id] DESC
        """)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        for row in rows:
            record = dict(zip(columns, row))
            manager_emails = record.get('Reporting_Plan_Managers', '')
            email_list = [e.strip().lower() for e in manager_emails.split('||') if e.strip()]
            if email.lower() in email_list:
                assigned_plans.append({
                    'id': record['id'],
                    'Reporting_Plan_Name': record['Reporting_Plan_Name'],
                    'Reporting_Year': record['Reporting_Year'],
                    'Reporting_Due_Date': record['Reporting_Due_Date'],  # datetime
                    'Reporting_Plan_Status': record['Reporting_Plan_Status']
                })

    except Exception as e:
        print(f"Error fetching assigned reporting plans: {e}")
    finally:
        if conn:
            conn.close()

    return assigned_plans



# Fetch execution plans by id
def fetch_reporting_plan_by_id(reporting_id):
    reporting_record = None
    sub_categories_by_category = {}

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP 1
                [Reporting_Plan_Name],
                [Reporting_Year],
                [Reporting_Due_Date],
                [Reporting_Main_Folder],
                [Reporting_SUb_Folder_1],
                [Reporting_SUb_Folder_2],
                [Reporting_SUb_Folder_3],
                [Reporting_Plan_Scope],
                [Reporting_Plan_Objectives],
                [Reporting_Plan_Senior_Managers],
                [Reporting_Plan_Junior-Managers]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
            WHERE id = ?
        """, (reporting_id,))
        row = cursor.fetchone()

        if row:
            columns = [desc[0] for desc in cursor.description]
            reporting_record = dict(zip(columns, row))

            # Prepare sub-folder structure
            main_folders = reporting_record["Reporting_Main_Folder"].split("||") if reporting_record["Reporting_Main_Folder"] else []

            for folder in main_folders:
                cleaned_folder = folder.strip()
                if cleaned_folder:
                    cursor.execute("""
                        SELECT DISTINCT [Reporting_SUb_Folder_1]
                        FROM [AuditPlanningDatabase].[dbo].[Reporting_SUb_Folders]
                        WHERE [Main_Folder_Name] = ?
                    """, (cleaned_folder,))
                    sub1 = [row[0] for row in cursor.fetchall()]
                    sub_categories_by_category[cleaned_folder] = {'sub_folder_1': sub1}

    except Exception as e:
        print(f"Error fetching reporting record by ID: {e}")
    finally:
        if conn:
            conn.close()

    return reporting_record, sub_categories_by_category




def fetch_reporting_subfolder_options(main_folder):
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
            SELECT DISTINCT [Reporting_SUb_Folder_1]
            FROM [AuditPlanningDatabase].[dbo].[Reporting_SUb_Folders]
            WHERE [Main_Folder_Name] = ?
        """, (main_folder,))
        sf1_list = [row[0] for row in cursor.fetchall()]
        results['sub_folder_1'] = sf1_list

        # Fetch Sub Folder 2 by Sub Folder 1
        for sf1 in sf1_list:
            cursor.execute("""
                SELECT DISTINCT [Reporting_SUb_Folder_2]
                FROM [AuditPlanningDatabase].[dbo].[Reporting_SUb_Folders]
                WHERE [Main_Folder_Name] = ? AND [Reporting_SUb_Folder_1] = ?
            """, (main_folder, sf1))
            results['sub_folder_2_by_sf1'][sf1] = [row[0] for row in cursor.fetchall()]

            # Fetch Sub Folder 3 by Sub Folder 2
            for sf2 in results['sub_folder_2_by_sf1'][sf1]:
                cursor.execute("""
                    SELECT DISTINCT [Reporting_SUb_Folder_3]
                    FROM [AuditPlanningDatabase].[dbo].[Reporting_SUb_Folders]
                    WHERE [Main_Folder_Name] = ? AND [Reporting_SUb_Folder_1] = ? AND [Reporting_SUb_Folder_2] = ?
                """, (main_folder, sf1, sf2))
                results['sub_folder_3_by_sf2'][sf2] = [row[0] for row in cursor.fetchall()]
    except Exception as e:
        print(f"Error fetching subfolders: {e}")
    finally:
        if conn:
            conn.close()

    return results


# Audit Manager Update execution plan
def update_reporting_plan_reassignment(conn, reporting_id, form_data, sub_categories_by_category):
    try:
        cursor = conn.cursor()

        reporting_plan_name = form_data.get("Report_Plan_Name")
        reporting_year = form_data.get("Report_Year")
        reporting_due_date = form_data.get("Report_Due_Date")
        reporting_plan_scope = form_data.get("Report_Plan_Scope")
        reporting_plan_objectives = form_data.get("Report_Plan_Objectives")

        selected_main_folders = form_data.getlist("folders[]")
        main_folder_string = "||".join(selected_main_folders)

        sub_folder_1_list, sub_folder_2_list, sub_folder_3_list = [], [], []

        for i in range(len(selected_main_folders)):
            sub_folder_1_list.extend(form_data.getlist(f"sub_folder_1_{i}[]"))

        sub_folder_2_list.extend(form_data.getlist("sub_folder_2[]"))
        sub_folder_3_list.extend(form_data.getlist("sub_folder_3[]"))

        sub_folder_1_string = "||".join(sub_folder_1_list)
        sub_folder_2_string = "||".join(sub_folder_2_list)
        sub_folder_3_string = "||".join(sub_folder_3_list)

        # Fix: Jinja loop.index starts at 1
        senior_combined, junior_combined = [], []
        for idx in range(1, len(selected_main_folders) + 1):
            senior_combined.extend(form_data.getlist(f"senior_auditors_{idx}[]"))
            junior_combined.extend(form_data.getlist(f"junior_auditors_{idx}[]"))

        senior_string = "||".join(senior_combined)
        junior_string = "||".join(junior_combined)

        status_update = "Re-Assigned to Senior and Junior Auditors"

        cursor.execute("""
            UPDATE [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
            SET 
                [Reporting_Year] = ?,
                [Reporting_Due_Date] = ?,
                [Reporting_Main_Folder] = ?,
                [Reporting_SUb_Folder_1] = ?,
                [Reporting_SUb_Folder_2] = ?,
                [Reporting_SUb_Folder_3] = ?,
                [Reporting_Plan_Scope] = ?,
                [Reporting_Plan_Objectives] = ?,
                [Reporting_Plan_Senior_Managers] = ?,
                [Reporting_Plan_Junior-Managers] = ?,
                [Reporting_Plan_Status] = ?
            WHERE [Reporting_Plan_Name] = ? AND [id] = ?
        """, (
            reporting_year,
            reporting_due_date,
            main_folder_string,
            sub_folder_1_string,
            sub_folder_2_string,
            sub_folder_3_string,
            reporting_plan_scope,
            reporting_plan_objectives,
            senior_string,
            junior_string,
            status_update,
            reporting_plan_name,
            reporting_id
        ))

        conn.commit()
        return True

    except Exception as e:
        print(f"Error updating reporting plan: {e}")
        return False




