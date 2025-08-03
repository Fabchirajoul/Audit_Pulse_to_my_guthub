from db_utils import get_db_connection  # adjust if already in same file



def fetch_distinct_audit_pulse_departments():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT Departments_Within_Audit_Pulse 
        FROM [AuditPlanningDatabase].[dbo].[1_Audit_Pulse_Departments]
        WHERE Departments_Within_Audit_Pulse IS NOT NULL
    """)

    results = [row[0] for row in cursor.fetchall()]
    conn.close()
    return results
