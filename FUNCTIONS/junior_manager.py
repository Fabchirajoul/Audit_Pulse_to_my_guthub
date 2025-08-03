from db_utils import get_db_connection  # use your actual DB connection import

def fetch_audit_plans_for_junior_manager(email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP (1000) 
                [id],
                [created_at],
                [created_by],
                [Audit_Plan_Name],
                [Audit_Plan_Category],
                [Audit_year],
                [Audit_Department],
                [Audit_Plan_Due_date],
                [Audit_Plan_Audit_Managers],
                [Audit_Plan_Scope_of_Work],
                [Audit_Plan_Objectives],
                [Audit_Plan_Risk_Level],
                [Audit_Plan_Risk_Senior_Managers],
                [Audit_Plan_Risk_Junior-Managers],
                [Audit_Plan_Status]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE [Audit_Plan_Risk_Junior-Managers] = ?
            ORDER BY [created_at] DESC
        """, (email,))

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        return result

    except Exception as e:
        print("Error fetching audit plans:", e)
        return []

    finally:
        cursor.close()
        conn.close()
