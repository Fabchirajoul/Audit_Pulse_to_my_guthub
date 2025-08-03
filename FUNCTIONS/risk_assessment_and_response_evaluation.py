from flask import request, session
from datetime import datetime
from db_utils import get_db_connection

def senior_auditor_evaluation_of_internal_control():
    try:
        email = session.get('email')
        audit_plan_name = request.form.get('Audit_Plan_Name')
        audit_id = request.form.get('audit_id')
        category = 'Risk Assessment and Response'
        sub_category = 'Evaluation of internal controls'

        # Multiple values as lists
        direct = request.form.getlist('direct[]')
        indirect = request.form.getlist('indirect[]')
        control_appropriate = request.form.getlist('Control_Appropriate')
        reason = request.form.getlist('direct_or_indirect_reason[]')
        implemented_control = request.form.getlist('implemented_control[]')
        workdone_record = request.form.getlist('workdone_record[]')
        deficiencies = request.form.getlist('control_deficiencies[]')
        conclude = request.form.getlist('audit_approach_conclusion[]')
        comment = request.form.get('comment')

        # Join with separator
        direct_str = '||'.join(direct)
        indirect_str = '||'.join(indirect)
        appropriate_str = '||'.join(control_appropriate)
        reason_str = '||'.join(reason)
        implemented_str = '||'.join(implemented_control)
        workdone_str = '||'.join(workdone_record)
        deficiencies_str = '||'.join(deficiencies)
        conclude_str = '||'.join(conclude)

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO [Audit_Planning_Risk_Assessment_and_Response_Evaluation] (
                initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name,
                Audit_Plan_Category, Audit_Plan_Sub_Category,
                Audit_Planning_Risk_assessment_per_assertion_Direct,
                Audit_Planning_Risk_assessment_per_assertion_Risk_factors_Indirect,
                Audit_Planning_Risk_assessment_per_assertion_Control_Appropriate,
                Audit_Planning_Risk_assessment_per_assertion_Why,
                Audit_Planning_Risk_assessment_per_assertion_Implemented_Control,
                Audit_Planning_Risk_assessment_per_assertion_Record_of_workdone,
                Audit_Planning_Risk_assessment_per_assertion_control_deficiencies,
                Audit_Planning_Risk_assessment_per_assertion_Overall_Conclude,
                Audit_Planning_Risk_assessment_per_assertion_comment,
                Audit_Plan_Sub_Category_Status,
                Audit_Plan_Sub_Category_Send_to_audit_Manager,
                Audit_Plan_Sub_Category_Send_to_audit_CAE
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now(), email, audit_plan_name,
            category, sub_category,
            direct_str, indirect_str, appropriate_str, reason_str,
            implemented_str, workdone_str, deficiencies_str, conclude_str, comment,
            'Performed', 'No', 'No'
        ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting evaluation of internal control:", e)
        return False

    finally:
        if cursor: cursor.close()
        if conn: conn.close()
