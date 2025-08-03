from db_utils import get_db_connection

def mark_subcategory_sent_to_audit_manager(audit_plan_name, category, sub_category):
    """
    Update the 'Send to Audit Manager' flag for a given sub-category if status is 'Performed'.
    """

    # Normalize and prepare for matching
    plan_name_clean = " ".join(audit_plan_name.strip().split())
    category_clean = " ".join(category.strip().split())
    sub_category_clean = " ".join(sub_category.strip().split())
    sub_key = sub_category_clean.lower()

    # Table mapping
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

    table = table_map.get(sub_key)
    if not table:
        print(f"[WARNING] Table not found for sub-category: '{sub_category}' (after lowercasing: '{sub_key}')")
        return False, f"Table not found for sub-category '{sub_category}'"

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Debugging info
        print(f"[DEBUG] 🔍 Checking status in table: {table}")
        print(f"[DEBUG] Parameters:")
        print(f" - Original Plan Name: '{audit_plan_name}'")
        print(f" - Original Category:  '{category}'")
        print(f" - Original SubCat:    '{sub_category}'")
        print(f" - Query Plan Name:    '{plan_name_clean}'")
        print(f" - Query Category:     '{category_clean}'")
        print(f" - Query SubCat:       '{sub_category_clean}'")

        # Step 1: Fetch only the status
        cursor.execute(f"""
            SELECT [Audit_Plan_Sub_Category_Status]
            FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE 
                LTRIM(RTRIM([Audit_Plan_Name])) = ? AND 
                LTRIM(RTRIM([Audit_Plan_Category])) = ? AND 
                LTRIM(RTRIM([Audit_Plan_Sub_Category])) = ?
        """, (plan_name_clean, category_clean, sub_category_clean))

        result = cursor.fetchone()
        if not result:
            print("[DEBUG] ❌ No record found.")
            return False, "Has not been conducted yet. Please Conduct."

        status = result[0].strip().lower()
        print(f"[DEBUG] ✅ Current status: '{status}'")

        if status != "performed":
            return False, "You need to conduct the audit before sending to the Audit Manager."

        # Step 2: Update the field
        cursor.execute(f"""
            UPDATE [AuditPlanningDatabase].[dbo].[{table}]
            SET [Audit_Plan_Sub_Category_Send_to_audit_Manager] = 'Yes'
            WHERE 
                LTRIM(RTRIM([Audit_Plan_Name])) = ? AND 
                LTRIM(RTRIM([Audit_Plan_Category])) = ? AND 
                LTRIM(RTRIM([Audit_Plan_Sub_Category])) = ?
        """, (plan_name_clean, category_clean, sub_category_clean))

        conn.commit()
        print(f"[DEBUG] ✅ Updated 'Send_to_audit_Manager' to 'Yes' in table {table}.")
        return True, f"{sub_category_clean} successfully sent to the Audit Manager."

    except Exception as e:
        print(f"[ERROR] Exception occurred: {e}")
        return False, "An error occurred while updating."

    finally:
        if cursor: cursor.close()
        if conn: conn.close()
        
        
def bulk_mark_sent_to_audit_manager(audit_plan_name):
    """
    Iterate through known subcategories and mark as 'sent to audit manager' if status is 'Performed'.
    Returns (success_list, failed_list).
    """

    # Mapping of subcategories (normalized lowercase) to actual database tables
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

    # Define the corresponding main category for each subcategory
    category_map = {
        "committee meeting minutes": "Minutes and Reports",
        "strategic documents": "Minutes and Reports",
        "audit team": "Component Audit Planning and Communication",
        "engagement letters": "Component Audit Planning and Communication",
        "minutes of meetings": "Component Audit Planning and Communication",
        "fraud reports and whistle blowing": "Minutes and Reports",
        "overall understanding of the municipality and its environment": "Risk-Based Audit Planning",
        "policies": "Minutes and Reports",
        "prior year annual financial statements": "Minutes and Reports",
        "risk assessment per assertion": "Risk Assessment and Response",
        "detailed audit plan": "Risk Assessment and Response",
        "evaluation of internal controls": "Risk Assessment and Response",
        "revised risk assessment": "Risk Assessment and Response",
        "risk assessment (risk register)": "Risk-Based Audit Planning",
        "annual internal audit plan": "Risk-Based Audit Planning",
        "audit action plan (upload)": "Risk-Based Audit Planning",
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment"
    }

    success_list = []
    failed_list = []

    for sub_key, table in table_map.items():
        category = category_map[sub_key]
        sub_category = sub_key.title()

        ok, msg = mark_subcategory_sent_to_audit_manager(
            audit_plan_name=audit_plan_name,
            category=category,
            sub_category=sub_category
        )

        if ok:
            success_list.append(sub_category)
        else:
            failed_list.append((sub_category, msg))

    return success_list, failed_list
