from flask import request, session
from db_utils import get_db_connection

def transform_columns_to_rows(column_data: dict) -> list:
    if not column_data:
        return []

    # Ensure each field becomes a list (split if needed)
    for key in column_data:
        value = column_data[key]
        if isinstance(value, str):
            column_data[key] = value.split("||")
        elif not isinstance(value, list):
            column_data[key] = [value]

    num_rows = len(next(iter(column_data.values())))
    rows = []

    for i in range(num_rows):
        row = {}
        for key in column_data:
            # Strip known prefixes for JS compatibility
            row[key.replace("Audit_Planning_assertion_", "")
               .replace("Audit_Planning_Detailed_audit_plan_", "")
               .replace("Audit_Planning_Revised_risk_assessment_", "")] = (
                   column_data[key][i] if i < len(column_data[key]) else ""
               )
        rows.append(row)

    return rows


def fetch_all_risk_response_data(email, audit_plan_name):
    result = {
        "risk_rows": [],
        "detail_rows": [],
        "revised_rows": [],
        "assertion": {}
    }

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # === 1. RISK ASSERTION ROWS ===
        cursor.execute("""
            SELECT
                Audit_Planning_Risk_assessment_and_response,
                Audit_Planning_Auditee,
                Audit_Planning_Period_End,
                Audit_Planning_date,
                Audit_Planning_W_P_Reference,
                Audit_Planning_assertion_Assertion,
                Audit_Planning_assertion_Risk_factors_identified,
                Audit_Planning_assertion_Consideration,
                Audit_Planning_assertion_Reason,
                Audit_Planning_assertion_Magnitude,
                Audit_Planning_assertion_Likelihood,
                Audit_Planning_assertion_Combined,
                Audit_Planning_assertion_Overall_assessment,
                Audit_Planning_assertion_Reasons,
                Audit_Planning_assertion_comment
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_assertion]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        row = cursor.fetchone()
        if row:
            keys = [desc[0] for desc in cursor.description]
            data = dict(zip(keys, row))
            split_keys = [k for k in data if "assertion_" in k and k != "Audit_Planning_assertion_comment"]
            split_data = {k: data[k] for k in split_keys}
            result["risk_rows"] = transform_columns_to_rows(split_data)
            for k in data:
                if k not in split_keys:
                    result["assertion"][k] = data[k]

        # === 2. DETAILED AUDIT PLAN ROWS ===
        cursor.execute("""
            SELECT
                Audit_Planning_Detailed_audit_plan_Required,
                Audit_Planning_Detailed_audit_plan_ToC,
                Audit_Planning_Detailed_audit_plan_SAP,
                Audit_Planning_Detailed_audit_plan_SToD,
                Audit_Planning_Detailed_audit_plan_Unknown,
                Audit_Planning_Detailed_audit_plan_Timing,
                Audit_Planning_Detailed_audit_plan_ToC_Link,
                Audit_Planning_Detailed_audit_plan_SAP_Link,
                Audit_Planning_Detailed_audit_plan_SToD_Link
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        row = cursor.fetchone()
        if row:
            keys = [desc[0] for desc in cursor.description]
            detail_data = dict(zip(keys, row))
            result["detail_rows"] = transform_columns_to_rows(detail_data)
            
            
       # == 4 evaluation ==


        # === 3. REVISED RISK ROWS ===
        cursor.execute("""
            SELECT
                Audit_Planning_Revised_risk_assessment_Reason_for_revision,
                Audit_Planning_Revised_risk_assessment_Require_Audit,
                Audit_Planning_Revised_risk_assessment_Why,
                Audit_Planning_Revised_risk_assessment_Magnitude,
                Audit_Planning_Revised_risk_assessment_Likelihood,
                Audit_Planning_Revised_risk_assessment_Combined,
                Audit_Planning_Revised_risk_assessment_Overall_assessment,
                Audit_Planning_Revised_risk_assessment_Required,
                Audit_Planning_Revised_risk_assessment_TOC,
                Audit_Planning_Revised_risk_assessment_SAP,
                Audit_Planning_Revised_risk_assessment_SToD,
                Audit_Planning_Revised_risk_assessment_Timing,
                Audit_Planning_Revised_risk_assessment_TOC_Link,
                Audit_Planning_Revised_risk_assessment_SAP_Link,
                Audit_Planning_Revised_risk_assessment_SToD_Link
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        row = cursor.fetchone()
        if row:
            keys = [desc[0] for desc in cursor.description]
            revised_data = dict(zip(keys, row))
            result["revised_rows"] = transform_columns_to_rows(revised_data)

    except Exception as e:
        print("❌ Error Fetching Risk Data:", str(e))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return result
