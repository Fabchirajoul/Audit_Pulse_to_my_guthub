from datetime import datetime
from db_utils import get_db_connection

def insert_execution_plan_if_not_exists(data, session_email):
    conn = get_db_connection()
    cursor = conn.cursor()

    # ✅ Check if Execution Plan exists
    cursor.execute("""
        SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan]
        WHERE Execution_Plan_Name = ?
    """, (data['Execution_Plan_Name'],))
    
    if cursor.fetchone()[0] > 0:
        conn.close()
        return False

    created_at = datetime.now().strftime('%Y-%m-%d')

    # ✅ Insert into Execution_Create_New_Execution_plan
    cursor.execute("""
        INSERT INTO [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan] (
            created_at,
            created_by,
            Execution_Plan_Name,
            Execution_Year,
            Execution_Due_Date,
            Execution_Department,
            Execution_Main_Folder,
            Execution_Plan_Managers,
            Execution_Plan_Scope,
            Execution_Plan_Objectives,
            Execution_Plan_Status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Assigned to Audit Manager(s)')
    """, (
        created_at,
        session_email,
        data['Execution_Plan_Name'],
        data['Execution_Year'],
        data['Execution_Due_Date'],
        data['Execution_Department'],
        data['Execution_Main_Folder'],
        data['Execution_Plan_Managers'],
        data['Execution_Plan_Scope'],
        data['Execution_Plan_Objectives']
    ))

    conn.commit()
    conn.close()
    return True



def fetch_all_execution_plans_with_creator_name():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            e.Execution_Plan_Name,
            FORMAT(e.Execution_Year, 'yyyy') AS Execution_Year,
            FORMAT(e.Execution_Due_Date, 'MMMM yyyy') AS Execution_Due_Date,
            e.Execution_Plan_Status,
            ISNULL(r.FullNames, e.created_by) AS created_by_fullname
        FROM [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan] AS e
        LEFT JOIN [AuditPlanningDatabase].[dbo].[Audit_Planning_Register] AS r
            ON LOWER(LTRIM(RTRIM(e.created_by))) = LOWER(LTRIM(RTRIM(r.email)))
        ORDER BY e.id DESC
    """)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]
    results = [dict(zip(columns, row)) for row in rows]

    conn.close()
    return results
