from db_utils import get_db_connection  # use your actual DB connection import

def fetch_audit_plans_for_senior_manager(email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch all audit plans where the email appears in the senior manager assignment string
        cursor.execute("""
            SELECT 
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
            WHERE [Audit_Plan_Risk_Senior_Managers] LIKE ?
            ORDER BY [created_at] DESC
        """, (f'%{email}%',))

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]

        return result

    except Exception as e:
        print("Error fetching audit plans:", e)
        return []

    finally:
        if cursor: cursor.close()
        if conn: conn.close()


# Fetching assigned audit to re-asign to junior managers
def senior_auditor_fetch_audit_by_id(audit_id, email):
    def parse_assignments(assign_str):
        if not assign_str:
            return []
        parts = [p.strip() for p in assign_str.split("||")]
        parsed = []
        i = 0
        while i < len(parts) - 1:
            sub_cat = parts[i]
            emails = parts[i + 1]
            parsed.append({
                "sub_category": sub_cat,
                "emails": [e.strip() for e in emails.split(",") if e.strip()]
            })
            i += 2
        return parsed

    senior_audit_record = {}
    sub_categories_by_category = {}

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT TOP 1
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
                [Audit_Plan_Status],
                [Audit_Plan_Sub_Category_Status]           
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE id = ?
        """, (audit_id,))
        row = cursor.fetchone()

        if row:
            columns = [desc[0] for desc in cursor.description]
            senior_audit_record = dict(zip(columns, row))

            # Parse all assignments
            senior_audit_record["senior_assignments"] = parse_assignments(senior_audit_record.get("Audit_Plan_Risk_Senior_Managers"))
            senior_audit_record["junior_assignments"] = parse_assignments(senior_audit_record.get("Audit_Plan_Risk_Junior-Managers"))

            # Build category-subcategory mapping
            categories = [c.strip() for c in senior_audit_record.get("Audit_Plan_Category", "").split("||") if c.strip()]
            for cat in categories:
                cursor.execute("""
                    SELECT DISTINCT [sub_folder_template]
                    FROM [AuditPlanningDatabase].[dbo].[Planning_Documents_SUb_folder_items]
                    WHERE sub_folder_name = ?
                """, (cat,))
                sub_cats = [r[0] for r in cursor.fetchall()]
                if sub_cats:
                    sub_categories_by_category[cat] = sub_cats

    except Exception as e:
        print(f"Error fetching audit record: {e}")
    finally:
        if conn:
            conn.close()

    return senior_audit_record, sub_categories_by_category


def parse_assignments(assign_str):
    if not assign_str:
        return {}

    email_map = {}
    parts = [p.strip() for p in assign_str.split("||") if p.strip()]
    i = 0
    while i < len(parts) - 2:
        main_category = parts[i]
        email_str = parts[i + 1]
        sub_category = parts[i + 2]
        emails = [e.strip() for e in email_str.split(",") if e.strip()]
        for email in emails:
            if email not in email_map:
                email_map[email] = []
            email_map[email].append({
                "main_category": main_category,
                "sub_category": sub_category
            })
        i += 3  # Move to next main-cat, email, sub-cat set
    return email_map











