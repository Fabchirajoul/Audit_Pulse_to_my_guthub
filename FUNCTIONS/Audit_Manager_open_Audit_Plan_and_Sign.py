from db_utils import get_db_connection
import re

from datetime import datetime
import re

def update_review_status_for_audit(audit_plan_name, main_category, sub_category, action, comment, created_by):
    import re
    from datetime import datetime
    conn = None
    cursor = None

    table_map = {
        "committee meeting minutes": "Audit_Planning_Committee_Meeting_Minutes",
        "strategic documents": "Audit_Planning_Strategic_Documents",
        "audit team": "Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team",
        "engagement letters": "Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters",
        "minutes of meetings": "Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings",
        "fraud reports and whistle blowing": "Audit_Planning_Fraud_Reports_and_Whistle_Blowing",
        "overall understanding of the municipality and its environment": "Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment",
        "policies": "Audit_Planning_Policies",
        "prior year annual financial statements": "Audit_Planning_Prior_Year_Annual_Financial_Statements",
        "risk assessment per assertion": "Audit_Planning_Risk_Assessment_and_Response_assertion",
        "detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan",
        "evaluation of internal controls": "Audit_Planning_Risk_Assessment_and_Response_Evaluation",
        "revised risk assessment": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        "risk assessment (risk register)": "Audit_Planning_Risk_Assessment_Risk_Register",
        "annual internal audit plan": "Audit_Planning_Annual_Internal_Audit_Plan",
        "audit action plan (upload)": "Audit_Planning_Audit_Action_Plan_Upload",
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
    }

    sub_category_key = re.sub(r'\s+', ' ', sub_category.strip().lower())

    if sub_category_key == "cash and cash equivalents":
        table_names = [
            "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence",
            "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments",
            "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits"
        ]
    elif sub_category_key == "inventory and capital assets":
        table_names = [
            "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
            "Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors",
            "Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory"
        ]
    elif sub_category_key == "mfma consequence management":
        table_names = [
            "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management"
        ]
    elif sub_category_key == "perf mgmt monitoring reporting - mfma":
        table_names = [
            "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring"
        ]
    elif sub_category_key == "purchases payables and payments":
        table_names = [
            "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment",
            "Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services"
        ]
    elif sub_category_key == "revenue receivables and receipts":
        table_names = [
            "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts",
            "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables",
            "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange",
            "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange"
        ]
    elif sub_category_key == "strategic planning and budgeting_munis":
        table_names = [
            "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting",
            "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning"
        ]
    else:
        table_name = table_map.get(sub_category_key)
        if not table_name:
            return f"[ERROR] Table mapping not found for sub-category: {sub_category}"
        table_names = [table_name]

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        for table in table_names:
            if action == 'approve':
                cursor.execute(f"""
                    UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                    SET Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager = 'Yes'
                    WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                      AND LTRIM(RTRIM(Audit_Plan_Category)) = ?
                      AND LTRIM(RTRIM(Audit_Plan_Sub_Category)) = ?
                """, (audit_plan_name, main_category, sub_category))

            elif action == 'disapprove':
                cursor.execute(f"""
                    SELECT Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager
                    FROM [AuditPlanningDatabase].[dbo].[{table}]
                    WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                      AND LTRIM(RTRIM(Audit_Plan_Category)) = ?
                      AND LTRIM(RTRIM(Audit_Plan_Sub_Category)) = ?
                """, (audit_plan_name, main_category, sub_category))
                current_status = cursor.fetchone()

                if current_status and current_status[0] and current_status[0].strip().lower() == 'yes':
                    cursor.execute(f"""
                        UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                        SET 
                            Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager = 'No',
                            Audit_Plan_Sub_Category_Send_to_audit_Manager = 'No'
                        WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                          AND LTRIM(RTRIM(Audit_Plan_Category)) = ?
                          AND LTRIM(RTRIM(Audit_Plan_Sub_Category)) = ?
                    """, (audit_plan_name, main_category, sub_category))
                else:
                    cursor.execute(f"""
                        UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                        SET Audit_Plan_Sub_Category_Send_to_audit_Manager = 'No'
                        WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                          AND LTRIM(RTRIM(Audit_Plan_Category)) = ?
                          AND LTRIM(RTRIM(Audit_Plan_Sub_Category)) = ?
                    """, (audit_plan_name, main_category, sub_category))
            else:
                return f"[ERROR] Invalid action: {action}"

        # Insert verdict log
        final_comment = comment if action == 'disapprove' else "Audit plan approved by audit manager"
        cursor.execute("""
            INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan_decision_verdict]
            ([created_at], [created_by], [Audit_Plan_Name], [Audit_Plan_Category], [Audit_Plan_Sub_Category], [Audit_Plan_verdict], [Audit_Plan_verdict_comment])
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (datetime.now(), created_by, audit_plan_name, main_category, sub_category, action, final_comment))

        conn.commit()
        return "[SUCCESS] Status updated and verdict logged."

    except Exception as e:
        return f"[ERROR] Failed to update audit record: {e}"

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()




