from db_utils import get_db_connection

def get_sub_category_status(audit_plan_name: str, category: str, sub_category: str):
    """
    Fetches the status, audit manager sent flag, and CAE sent flag for a sub-category.
    Returns a tuple: (status, sent_to_manager, sent_to_cae)
    """

    # Save originals for debugging
    original_audit_plan_name = audit_plan_name
    original_category = category
    original_sub_category = sub_category

    # Normalize inputs to lowercase, remove extra spaces
    audit_plan_name = " ".join(audit_plan_name.strip().lower().split())
    category = " ".join(category.strip().lower().split())
    sub_category = " ".join(sub_category.strip().lower().split())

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
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        
        # Business process 
        "cash and cash equivalents": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
        "inventory and capital assets": "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
        "mfma consequence management": "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management",
        # "payroll compensation of employees and employee benefit - mfma": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
        "perf mgmt monitoring reporting - mfma": "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring",
        "purchases payables and payments": "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment",
        "revenue receivables and receipts": "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts",
        "scm system": "Audit_Planning_Business_Process_SCM_system_SCM_policy_MFMA",
        "strategic planning and budgeting_munis": "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning",
        # "understanding the entitys internal control relevant to the audit": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
    
    
    }

    table = table_map.get(sub_category)
    if not table:
        print(f"[WARNING] Table not found for sub-category: '{original_sub_category}' (after lowercasing: '{sub_category}')")
        return "Pending", "No", "No"

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = f"""
            SELECT TOP 1 
                [Audit_Plan_Sub_Category_Status], 
                [Audit_Plan_Sub_Category_Send_to_audit_Manager], 
                [Audit_Plan_Sub_Category_Send_to_audit_CAE]
            FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE 
                REPLACE(REPLACE(LOWER(LTRIM(RTRIM([Audit_Plan_Name]))), '  ', ' '), '  ', ' ') = ? AND
                REPLACE(REPLACE(LOWER(LTRIM(RTRIM([Audit_Plan_Category]))), '  ', ' '), '  ', ' ') = ? AND
                REPLACE(REPLACE(LOWER(LTRIM(RTRIM([Audit_Plan_Sub_Category]))), '  ', ' '), '  ', ' ') = ?
            ORDER BY [initiate_at] DESC;
        """

        print(f"\n[DEBUG] 🔍 Checking status in table: {table}")
        print(f"[DEBUG] Parameters:")
        print(f" - Original Plan Name: '{original_audit_plan_name}'")
        print(f" - Original Category:  '{original_category}'")
        print(f" - Original SubCat:    '{original_sub_category}'")
        print(f" - Query Plan Name:    '{audit_plan_name}'")
        print(f" - Query Category:     '{category}'")
        print(f" - Query SubCat:       '{sub_category}'\n")

        cursor.execute(query, (audit_plan_name, category, sub_category))
        row = cursor.fetchone()

        print("[DEBUG] Result row:", row)

        if row:
            return row[0] or "Pending", row[1] or "No", row[2] or "No"
        else:
            print("[DEBUG] ❌ No match found. Consider manually checking what’s stored in that table.")
            return "Pending", "No", "No"

    except Exception as e:
        print("[ERROR] Exception occurred while fetching status:", e)
        return "Pending", "No", "No"

    finally:
        if 'conn' in locals():
            conn.close()
