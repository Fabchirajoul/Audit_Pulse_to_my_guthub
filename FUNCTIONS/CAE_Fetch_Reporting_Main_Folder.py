from db_utils import get_db_connection

def fetch_reporting_main_folders():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT [id], [Main_Folder_Name]
        FROM [AuditPlanningDatabase].[dbo].[Reporting_Main_Folder]
    """)
    rows = cursor.fetchall()
    folders = [{"id": row[0], "name": row[1]} for row in rows]

    cursor.close()
    conn.close()
    return folders
