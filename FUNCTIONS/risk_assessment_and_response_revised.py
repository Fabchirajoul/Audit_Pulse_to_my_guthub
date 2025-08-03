from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection

def senior_auditor_revised_risk_plan():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        audit_plan_name = request.form.get('Audit_Plan_Name')

        if not email or not audit_plan_name:
            flash("Missing session or audit plan name.", "danger")
            return False

        audit_plan_category = 'Risk Assessment and Response'
        sub_category = 'Revised risk assessment and detailed audit plan'

        # Form inputs
        reason_for_revision = request.form.getlist("Reason for revision")
        require_audit = request.form.getlist("Require Audit")
        why = request.form.getlist("Why")
        magnitude = request.form.getlist("Magnitude")
        likelihood = request.form.getlist("Likelihood")
        combined = request.form.getlist("Combined")
        overall_assessment = request.form.getlist("Assessment")
        required = request.form.getlist("Required")
        toc = request.form.getlist("TOC")
        sap = request.form.getlist("SAP")
        stod = request.form.getlist("SToD")
        timing = request.form.getlist("Timing")
        toc_link = request.form.getlist("TOC_Link")
        sap_link = request.form.getlist("SAP_Link")
        stod_link = request.form.getlist("SToD_Link")
        comment = request.form.get("comment")

        # Validate
        if not any(val.strip() for val in require_audit):
            flash("You need to recalculate the revised section to compute the 'Require Audit?' field.", "warning")
            return False

        # Check if record exists
        cursor.execute("""
            SELECT id FROM [Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        exists = cursor.fetchone()

        if not exists:
            flash("You need to first complete the initial Risk assessment section before revising.", "warning")
            return False

        # Perform update
        cursor.execute("""
            UPDATE [Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment]
            SET initiate_at = ?,
                Audit_Plan_Category = ?,
                Audit_Plan_Sub_Category = ?,
                Audit_Planning_Revised_risk_assessment_Reason_for_revision = ?,
                Audit_Planning_Revised_risk_assessment_Require_Audit = ?,
                Audit_Planning_Revised_risk_assessment_Why = ?,
                Audit_Planning_Revised_risk_assessment_Magnitude = ?,
                Audit_Planning_Revised_risk_assessment_Likelihood = ?,
                Audit_Planning_Revised_risk_assessment_Combined = ?,
                Audit_Planning_Revised_risk_assessment_Overall_assessment = ?,
                Audit_Planning_Revised_risk_assessment_Required = ?,
                Audit_Planning_Revised_risk_assessment_TOC = ?,
                Audit_Planning_Revised_risk_assessment_SAP = ?,
                Audit_Planning_Revised_risk_assessment_SToD = ?,
                Audit_Planning_Revised_risk_assessment_Timing = ?,
                Audit_Planning_Revised_risk_assessment_TOC_Link = ?,
                Audit_Planning_Revised_risk_assessment_SAP_Link = ?,
                Audit_Planning_Revised_risk_assessment_SToD_Link = ?,
                Audit_Planning_Revised_risk_assessment_comment = ?,
                [Audit_Plan_Sub_Category_Status] = ?,
                [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (
            datetime.now(),
            audit_plan_category,
            sub_category,
            '||'.join(reason_for_revision),
            '||'.join(require_audit),
            '||'.join(why),
            '||'.join(magnitude),
            '||'.join(likelihood),
            '||'.join(combined),
            '||'.join(overall_assessment),
            '||'.join(required),
            '||'.join(toc),
            '||'.join(sap),
            '||'.join(stod),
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
        flash("Revised risk section successfully updated.", "success")
        return True

    except Exception as e:
        print("Error updating revised risk section:", e)
        flash("An error occurred while updating the revised risk section.", "danger")
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()