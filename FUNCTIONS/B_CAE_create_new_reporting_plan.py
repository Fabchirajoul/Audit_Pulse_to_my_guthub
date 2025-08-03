from datetime import datetime
from db_utils import get_db_connection

def insert_reporting_plan_if_not_exists(data, session_email):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if Reporting Plan Name already exists
    cursor.execute("""
        SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan]
        WHERE Reporting_Plan_Name = ?
    """, (data['Reporting_Plan_Name'],))

    if cursor.fetchone()[0] > 0:
        conn.close()
        return False

    created_at = datetime.now().strftime('%Y-%m-%d')

    cursor.execute("""
        INSERT INTO [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan] (
            created_at,
            created_by,
            Reporting_Plan_Name,
            Reporting_Year,
            Reporting_Due_Date,
            Reporting_Department,
            Reporting_Main_Folder,
            Reporting_Plan_Managers,
            Reporting_Plan_Scope,
            Reporting_Plan_Objectives,
            Reporting_Plan_Status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Assigned to Audit Manager(s)')
    """, (
        created_at,
        session_email,
        data['Reporting_Plan_Name'],
        data['Reporting_Year'],
        data['Reporting_Due_Date'],
        data['Reporting_Department'],
        data['Reporting_Main_Folder'],
        data['Reporting_Plan_Managers'],
        data['Reporting_Plan_Scope'],
        data['Reporting_Plan_Objectives']
    ))

    conn.commit()
    conn.close()
    return True




def fetch_all_reporting_plans_with_creator_name():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            e.id,
            e.Reporting_Plan_Name,
            e.Reporting_Year,
            e.Reporting_Due_Date,
            e.Reporting_Plan_Status,
            ISNULL(r.FullNames, e.created_by) AS created_by_fullname
        FROM [AuditPlanningDatabase].[dbo].[Reporting_Create_New_Reporting_plan] AS e
        LEFT JOIN [AuditPlanningDatabase].[dbo].[Audit_Planning_Register] AS r
            ON LOWER(LTRIM(RTRIM(e.created_by))) = LOWER(LTRIM(RTRIM(r.email)))
        ORDER BY e.id DESC
    """)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    results = [dict(zip(columns, row)) for row in rows]

    conn.close()
    return results

