from db_utils import get_db_connection
from FUNCTIONS.senior_auditor_send_to_audit_manager import mark_subcategory_sent_to_audit_manager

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
