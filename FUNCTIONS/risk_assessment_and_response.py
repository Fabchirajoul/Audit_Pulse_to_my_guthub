from flask import request, session
from datetime import datetime
from db_utils import get_db_connection

def senior_auditor_Risk_assessment_per_assertion():
    if not session.get('email'):
        return False

    try:
        email = session['email']
        audit_plan_name = request.form.get('Audit_Plan_Name')
        audit_id = request.form.get('audit_id')
        risk_assessment = request.form.get('Risk_assessment_and_response')
        auditee = request.form.get('Auditee')
        period_end = request.form.get('Period_end')
        date = request.form.get('Date')
        wp_ref = request.form.get('W/P_reference')
        risk_comment = request.form.get('risk comment')

        assertions = request.form.getlist('Assertion')
        risks_identified = request.form.getlist('Risk factors identified')
        considerations = request.form.getlist('Consideration?')
        reasons = request.form.getlist('Reason')
        magnitudes = request.form.getlist('Magnitude')
        likelihoods = request.form.getlist('Likelihood')
        combineds = request.form.getlist('Combined')
        assessments = request.form.getlist('Assessment')
        assessment_reasons = request.form.getlist('Assessment Reasons')

        # Constants
        audit_category = 'Risk Assessment and Response'
        audit_sub_category = 'Risk assessment per assertion'

        # Helper to join values safely
        def join_field(values):
            return '||'.join(values).replace("'", "''")

        overall_assessment_joined = join_field(assessments)

        joined_data = {
            'Audit_Plan_Name_carried_out_by': email,
            'Audit_Plan_Name': audit_plan_name,
            'Audit_Planning_Risk_assessment_and_response': risk_assessment,
            'Audit_Planning_Auditee': auditee,
            'Audit_Planning_Period_End': period_end,
            'Audit_Planning_date': date,
            'Audit_Planning_W_P_Reference': wp_ref,
            'Audit_Planning_assertion_Assertion': join_field(assertions),
            'Audit_Planning_assertion_Risk_factors_identified': join_field(risks_identified),
            'Audit_Planning_assertion_Consideration': join_field(considerations),
            'Audit_Planning_assertion_Reason': join_field(reasons),
            'Audit_Planning_assertion_Magnitude': join_field(magnitudes),
            'Audit_Planning_assertion_Likelihood': join_field(likelihoods),
            'Audit_Planning_assertion_Combined': join_field(combineds),
            'Audit_Planning_assertion_Overall_assessment': overall_assessment_joined,
            'Audit_Planning_assertion_Reasons': join_field(assessment_reasons),
            'Audit_Planning_assertion_comment': risk_comment
        }

        conn = get_db_connection()
        cursor = conn.cursor()

        # Check existence in main table
        cursor.execute("""
            SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_assertion]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))
        existing = cursor.fetchone()

        if existing:
            record_id = existing[0]
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_assertion]
                SET
                    initiate_at = ?, Audit_Plan_Category = ?, Audit_Plan_Sub_Category = ?,
                    Audit_Planning_Risk_assessment_and_response = ?, Audit_Planning_Auditee = ?,
                    Audit_Planning_Period_End = ?, Audit_Planning_date = ?, Audit_Planning_W_P_Reference = ?,
                    Audit_Planning_assertion_Assertion = ?, Audit_Planning_assertion_Risk_factors_identified = ?,
                    Audit_Planning_assertion_Consideration = ?, Audit_Planning_assertion_Reason = ?,
                    Audit_Planning_assertion_Magnitude = ?, Audit_Planning_assertion_Likelihood = ?,
                    Audit_Planning_assertion_Combined = ?, Audit_Planning_assertion_Overall_assessment = ?,
                    Audit_Planning_assertion_Reasons = ?, Audit_Planning_assertion_comment = ?,
                    [Audit_Plan_Sub_Category_Status] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE id = ?
            """, (
                datetime.now(), audit_category, audit_sub_category,
                joined_data['Audit_Planning_Risk_assessment_and_response'], joined_data['Audit_Planning_Auditee'],
                joined_data['Audit_Planning_Period_End'], joined_data['Audit_Planning_date'],
                joined_data['Audit_Planning_W_P_Reference'], joined_data['Audit_Planning_assertion_Assertion'],
                joined_data['Audit_Planning_assertion_Risk_factors_identified'],
                joined_data['Audit_Planning_assertion_Consideration'], joined_data['Audit_Planning_assertion_Reason'],
                joined_data['Audit_Planning_assertion_Magnitude'], joined_data['Audit_Planning_assertion_Likelihood'],
                joined_data['Audit_Planning_assertion_Combined'], joined_data['Audit_Planning_assertion_Overall_assessment'],
                joined_data['Audit_Planning_assertion_Reasons'], joined_data['Audit_Planning_assertion_comment'],
                'Performed', 'No', 'No',  # move these before record_id
                record_id  # last
            ))


            # Update in Detailed Audit Plan
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan]
                SET Audit_Planning_Detailed_audit_plan_Required = ?
                WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
            """, (overall_assessment_joined, email, audit_plan_name))

            # Update in Revised Risk Assessment
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment]
                SET Audit_Planning_Revised_risk_assessment_Require_Audit = ?
                WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
            """, (overall_assessment_joined, email, audit_plan_name))

        else:
            # Insert new into main table
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_assertion] (
                    initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name, Audit_Plan_Category,
                    Audit_Plan_Sub_Category, Audit_Planning_Risk_assessment_and_response,
                    Audit_Planning_Auditee, Audit_Planning_Period_End, Audit_Planning_date,
                    Audit_Planning_W_P_Reference, Audit_Planning_assertion_Assertion,
                    Audit_Planning_assertion_Risk_factors_identified, Audit_Planning_assertion_Consideration,
                    Audit_Planning_assertion_Reason, Audit_Planning_assertion_Magnitude,
                    Audit_Planning_assertion_Likelihood, Audit_Planning_assertion_Combined,
                    Audit_Planning_assertion_Overall_assessment, Audit_Planning_assertion_Reasons,
                    Audit_Planning_assertion_comment,
                      [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                datetime.now(), joined_data['Audit_Plan_Name_carried_out_by'], joined_data['Audit_Plan_Name'],
                audit_category, audit_sub_category, joined_data['Audit_Planning_Risk_assessment_and_response'],
                joined_data['Audit_Planning_Auditee'], joined_data['Audit_Planning_Period_End'],
                joined_data['Audit_Planning_date'], joined_data['Audit_Planning_W_P_Reference'],
                joined_data['Audit_Planning_assertion_Assertion'], joined_data['Audit_Planning_assertion_Risk_factors_identified'],
                joined_data['Audit_Planning_assertion_Consideration'], joined_data['Audit_Planning_assertion_Reason'],
                joined_data['Audit_Planning_assertion_Magnitude'], joined_data['Audit_Planning_assertion_Likelihood'],
                joined_data['Audit_Planning_assertion_Combined'], joined_data['Audit_Planning_assertion_Overall_assessment'],
                joined_data['Audit_Planning_assertion_Reasons'], joined_data['Audit_Planning_assertion_comment'],
                 'Performed',
                'No',
                'No'
            ))

            # Insert into Detailed Audit Plan
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan] (
                    initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name, Audit_Plan_Category,
                    Audit_Plan_Sub_Category, Audit_Planning_Detailed_audit_plan_Required
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (datetime.now(), email, audit_plan_name, audit_category, audit_sub_category, overall_assessment_joined))

            # Insert into Revised Risk Assessment
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment] (
                    initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name, Audit_Plan_Category,
                    Audit_Plan_Sub_Category, Audit_Planning_Revised_risk_assessment_Require_Audit
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, (datetime.now(), email, audit_plan_name, audit_category, audit_sub_category, overall_assessment_joined))

        conn.commit()
        return True

    except Exception as e:
        print("Error during risk assessment insertion/update:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

            
            


