from collections import defaultdict
from db_utils import get_db_connection  # Ensure this import works in your app

def cae_view_audit_plan_updated(audit_plan_name):
    grouped_results = defaultdict(list)
    audit_metadata = {
        "created_by": "",
        "audit_managers": [],
        "senior_auditors": [],
        "junior_auditors": []
    }

    table_map = {
        "committee meeting minutes": "Audit_Planning_Committee_Meeting_Minutes",
        "strategic documents": "Audit_Planning_Strategic_Documents",
        "audit team": "Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team",
        "engagement letters": "Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters",
        "minutes of meetings": "Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings",
        "fraud reports and whistle blowing": "Audit_Planning_Fraud_Reports_and_Whistle_Blowing",
        "overall understanding of the municipality and its environment": "Audit_Planning_Overall_Understanding_of_the_Municipality_and_ItS_Environment",
        "policies": "Audit_Planning_Policies",
        "prior year annual financial statements": "Audit_Planning_Prior_Year_Annual_Financial_Statements",
        "risk assessment per assertion": "Audit_Planning_Risk_Assessment_and_Response_assertion",
        "detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan",
        "evaluation of internal controls": "Audit_Planning_Risk_Assessment_and_Response_Evaluation",
        "revised risk assessment": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        "risk assessment (risk register)": "Audit_Planning_Risk_Assessment_Risk_Register",
        "annual internal audit plan": "Audit_Planning_Annual_Internal_Audit_Plan",
        "audit action plan (upload)": "Audit_Planning_Audit_Action_Plan_Upload",
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment"
    }

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Grouped reviewed submissions
        for _, table in table_map.items():
            cursor.execute(f"""
                SELECT Audit_Plan_Category, Audit_Plan_Sub_Category
                FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                AND Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager = 'Yes'
            """, (audit_plan_name,))
            for row in cursor.fetchall():
                grouped_results[row.Audit_Plan_Category].append(row.Audit_Plan_Sub_Category)

        # Fetch team members from the plan
        cursor.execute("""
    SELECT TOP 1 [created_by], 
                 [Audit_Plan_Risk_Senior_Managers], 
                 [Audit_Plan_Risk_Junior-Managers], 
                 [Audit_Plan_Audit_Managers]
    FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
    WHERE LTRIM(RTRIM([Audit_Plan_Name])) = ?
""", (audit_plan_name,))

        plan_row = cursor.fetchone()

        if plan_row:
            audit_metadata["created_by"] = plan_row[0]

            def fetch_names(email_str):
                emails = [e.strip() for e in (email_str or "").split("||") if e.strip()]
                if not emails:
                    return []
                cursor.execute(f"""
                    SELECT FullNames FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
                    WHERE email IN ({','.join(['?'] * len(emails))})
                """, emails)
                return [row[0] for row in cursor.fetchall()]

            audit_metadata["senior_auditors"] = fetch_names(plan_row[1])
            audit_metadata["junior_auditors"] = fetch_names(plan_row[2])
            audit_metadata["audit_managers"] = fetch_names(plan_row[3])

    except Exception as e:
        print(f"[ERROR] CAE fetch failed: {e}")
        return {}, {}

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return dict(grouped_results), audit_metadata
