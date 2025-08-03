from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection

def senior_auditor_detailed_planning():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        audit_plan_name = request.form.get('Audit_Plan_Name')

        if not email or not audit_plan_name:
            flash("Missing session or audit plan name.", "danger")
            return False

        audit_plan_category = 'Risk Assessment and Response'
        sub_category = 'Detailed audit plan'

        # Field names aligned to frontend
        required = request.form.getlist("Required")
        toc = request.form.getlist("ToC")
        sap = request.form.getlist("SAP")
        stod = request.form.getlist("SToD")
        unknown = request.form.getlist("Unknown")
        timing = request.form.getlist("Timing")
        toc_link = request.form.getlist("ToC_Link")
        sap_link = request.form.getlist("SAP_Link")
        stod_link = request.form.getlist("SToD_Link")
        comment = request.form.get("detail comment")

        # Check if the detailed audit plan record exists
        cursor.execute("""
            SELECT id FROM [Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        existing = cursor.fetchone()

        if not existing:
            flash("You need to make a submission of the Risk assessment per assertion first.", "warning")
            return False

        # Perform update (Required now included)
        cursor.execute("""
            UPDATE [Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan]
    SET initiate_at = ?, 
        Audit_Plan_Category = ?, 
        Audit_Plan_Sub_Category = ?, 
        Audit_Planning_Detailed_audit_plan_Required = ?, 
        Audit_Planning_Detailed_audit_plan_ToC = ?, 
        Audit_Planning_Detailed_audit_plan_SAP = ?, 
        Audit_Planning_Detailed_audit_plan_SToD = ?, 
        Audit_Planning_Detailed_audit_plan_Unknown = ?, 
        Audit_Planning_Detailed_audit_plan_Timing = ?, 
        Audit_Planning_Detailed_audit_plan_ToC_Link = ?, 
        Audit_Planning_Detailed_audit_plan_SAP_Link = ?, 
        Audit_Planning_Detailed_audit_plan_SToD_Link = ?, 
        Audit_Planning_Detailed_audit_plan_comment = ?,
        [Audit_Plan_Sub_Category_Status] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ? 
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (
    datetime.now(),
    audit_plan_category,
    sub_category,
    '||'.join(required),
    '||'.join(toc),
    '||'.join(sap),
    '||'.join(stod),
    '||'.join(unknown),
    '||'.join(timing),
    '||'.join(toc_link),
    '||'.join(sap_link),
    '||'.join(stod_link),
    comment,
    'Performed',
    'No',
    'No',
    email,
    audit_plan_name
        ))

        conn.commit()
        flash("Detailed audit plan successfully updated.", "success")
        return True

    except Exception as e:
        print("Error updating detailed audit plan:", e)
        flash("An error occurred while updating the detailed audit plan.", "danger")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
