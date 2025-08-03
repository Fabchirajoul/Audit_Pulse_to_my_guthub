from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection

def insert_auditee_into_all_scm_tables_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "SCM system"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_SCM_system_SCM_policy_MFMA",
        "Audit_Planning_Business_Process_SCM_system_SCM_system"
    ]

    for table in target_tables:
        try:
            # Check if the record exists
            cursor.execute(f"""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE Audit_Plan_Name = ?
            """, (audit_plan_name,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute(f"""
                    UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                    SET
                        Audit_Plan_Name_carried_out_by = ?,
                        Audit_Plan_Category = ?,
                        Audit_Plan_Sub_Category = ?,
                        Audit_Plan_Auditee = ?,
                        Audit_Plan_Period_End = ?,
                        Audit_Plan_date = ?,
                        Audit_Plan_WP_Reference = ?,
                        Audit_Plan_Sub_Category_Status = ?
                    WHERE Audit_Plan_Name = ?
                """, (
                    carried_out_by, category, sub_category,
                    auditee, period_end, date, wp_ref, status,
                    audit_plan_name
                ))
            else:
                cursor.execute(f"""
                    INSERT INTO [AuditPlanningDatabase].[dbo].[{table}] (
                        initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name,
                        Audit_Plan_Category, Audit_Plan_Sub_Category,
                        Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date,
                        Audit_Plan_WP_Reference, Audit_Plan_Sub_Category_Status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    initiated_at, carried_out_by, audit_plan_name,
                    category, sub_category,
                    auditee, period_end, date, wp_ref, status
                ))
        except Exception as e:
            print(f"[ERROR] Failed for table {table}: {str(e)}")  # Or use logging module

    conn.commit()
    cursor.close()
    conn.close()
    
    
def fetch_all_scm_fucntions_info(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {

        
        "Audit_Planning_Business_Process_SCM_system_SCM_policy_MFMA" : "SCM Systems",
        "Audit_Planning_Business_Process_SCM_system_SCM_system" : "SCM Policy MFMA"
    }

    for table, key in table_map.items():
        cursor.execute(f"""
            SELECT TOP 1 * FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE Audit_Plan_Name = ?
            ORDER BY initiate_at DESC
        """, (audit_plan_name,))
        row = cursor.fetchone()

        if row:
            columns = [column[0] for column in cursor.description]
            row_dict = dict(zip(columns, row))

            # ✅ Format date field as 'YYYY-MM-DD' for HTML input if it exists
            if "Audit_Plan_date" in row_dict and row_dict["Audit_Plan_date"]:
                row_dict["Audit_Plan_date"] = row_dict["Audit_Plan_date"].strftime("%Y-%m-%d")

            result[key] = row_dict

    cursor.close()
    conn.close()
    return result