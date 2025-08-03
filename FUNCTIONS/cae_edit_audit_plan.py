from db_utils import get_db_connection

def fetch_audit_plan_details_by_name(audit_plan_name):
    result = {
        "Audit_Plan_Name": "",
        "Audit_year": "",
        "Audit_Plan_Due_date": "",
        "Audit_Department": [],
        "Audit_Plan_Category": [],
        "Audit_Plan_Audit_Managers": [],
        "Audit_Plan_Scope_of_Work": "",
        "Audit_Plan_Objectives": ""
    }

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                Audit_Plan_Name,
                Audit_year,
                Audit_Plan_Due_date,
                Audit_Department,
                Audit_Plan_Category,
                Audit_Plan_Audit_Managers,
                Audit_Plan_Scope_of_Work,
                Audit_Plan_Objectives
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
        """, (audit_plan_name,))
        row = cursor.fetchone()

        if row:
            result["Audit_Plan_Name"] = row.Audit_Plan_Name
            result["Audit_year"] = row.Audit_year
            result["Audit_Plan_Due_date"] = row.Audit_Plan_Due_date.strftime('%Y-%m-%d') if row.Audit_Plan_Due_date else ""
            result["Audit_Department"] = [d.strip() for d in (row.Audit_Department or "").split("||") if d.strip()]
            result["Audit_Plan_Category"] = [c.strip() for c in (row.Audit_Plan_Category or "").split("||") if c.strip()]
            result["Audit_Plan_Audit_Managers"] = [m.strip() for m in (row.Audit_Plan_Audit_Managers or "").split("||") if m.strip()]
            result["Audit_Plan_Scope_of_Work"] = row.Audit_Plan_Scope_of_Work or ""
            result["Audit_Plan_Objectives"] = row.Audit_Plan_Objectives or ""

    except Exception as e:
        print(f"[ERROR] Failed to fetch audit plan details: {e}")
    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return result
