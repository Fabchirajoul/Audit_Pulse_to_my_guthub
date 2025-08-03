from datetime import datetime
from db_utils import get_db_connection  # Ensure this is correctly imported
from flask import request, session

from datetime import datetime

from datetime import datetime

def insert_overall_understanding_of_municipality():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        initiate_at = datetime.now()
        audit_plan_name = request.form.get('Audit_Plan_Name')

        # Section A
        strategic_doc = ' || '.join(request.form.getlist('strategic_documents[]'))
        strategic_comment = ' || '.join(request.form.getlist('strategic_comments[]'))
        strategic_risk = ' || '.join(request.form.getlist('strategic_risks[]'))

        # Section B
        committee_name = ' || '.join(request.form.getlist('comittee[]'))
        committee_risks = ' || '.join(request.form.getlist('commitee_risks[]'))
        committee_date_raw = request.form.getlist('meeting_date[]')
        committee_date = (
    datetime.strptime(committee_date_raw[0], "%Y-%m-%d").date().strftime("%Y-%m-%d")
    if committee_date_raw and committee_date_raw[0]
    else None
)


        # Section C
        report = ' || '.join(request.form.getlist('report[]'))
        report_risks = ' || '.join(request.form.getlist('report_risks[]'))
        report_date_raw = request.form.getlist('report_date[]')
        report_date = (
    datetime.strptime(report_date_raw[0], "%Y-%m-%d").date().strftime("%Y-%m-%d")
    if report_date_raw and report_date_raw[0]
    else None
)


        # Section D
        name = ' || '.join(request.form.getlist('name[]'))
        position = ' || '.join(request.form.getlist('position[]'))
        key_points = ' || '.join(request.form.getlist('key_points[]'))
        interest_declared = ' || '.join(request.form.getlist('interest_to_declare[]'))
        interest_details = ' || '.join(request.form.getlist('interest_details[]'))
        fraud_knowledge = ' || '.join(request.form.getlist('fraud_knowledge[]'))
        fraud_details = ' || '.join(request.form.getlist('fraud_details[]'))
        risk_mgmt = ' || '.join(request.form.getlist('risk_identified[]'))

        # Section E
        platform = ' || '.join(request.form.getlist('platform[]'))
        summary = ' || '.join(request.form.getlist('summary[]'))
        risk_news = ' || '.join(request.form.getlist('risk_identified[]'))

        # Section F
        policy = ' || '.join(request.form.getlist('policy_name[]'))
        comments = ' || '.join(request.form.getlist('comments[]'))
        risk_policy = ' || '.join(request.form.getlist('risk_identified[]'))

        # Check if record exists
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment]
            WHERE Audit_Plan_Name = ?
        """, (audit_plan_name,))
        exists = cursor.fetchone()[0]

        if exists:
            # Update
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment]
                SET
                  initiate_at = ?, 
                  Audit_Plan_Name_carried_out_by = ?,
                  [Audit_Plan_Strategic_and_Legal Documents_document_title] = ?,
                  [Audit_Plan_comment] = ?,
                  [Audit_Plan_Strategic_and_Legal Documents_date_of_meeting] = ?,
                  [Audit_Plan_Strategic_and_Legal Documents_Risk_Identified] = ?,
                  [Audit_Plan_Committee_Meeting_Name] = ?,
                  [Audit_Plan_Committee_Meeting_Risk_Identified] = ?,
                  [Audit_Plan_Committee_Meeting_Date] = ?,
                  [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Report] = ?,
                  [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_date_of_meeting] = ?,
                  [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Risk_Identified] = ?,
                  [Audit_Plan_Understanding_Management_Name] = ?,
                  [Audit_Plan_Understanding_Management_Position] = ?,
                  [Audit_Plan_Understanding_Management_Key_Points] = ?,
                  [Audit_Plan_Understanding_Management_Interest_Declared] = ?,
                  [Audit_Plan_Understanding_Management_Interest_Details] = ?,
                  [Audit_Plan_Understanding_Management_Knowledge_of_Fraud] = ?,
                  [Audit_Plan_Understanding_Management_Fraud_Details] = ?,
                  [Audit_Plan_Understanding_Management_Risk_Identified] = ?,
                  [Audit_Plan_Review_Local_News_Platform] = ?,
                  [Audit_Plan_Review_Local_News_Summary] = ?,
                  [Audit_Plan_Review_Local_News_Risk_Identified] = ?,
                  [Audit_Plan_Review_Departmental_Policies_Policy_Name] = ?,
                  [Audit_Plan_Review_Departmental_Policies_Comments] = ?,
                  [Audit_Plan_Review_Departmental_Policies_Risk_Identified] = ?,
                  [Audit_Plan_Sub_Category_Status] = ?,
                  [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
                  [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE Audit_Plan_Name = ?
            """, (
                initiate_at, email,
                strategic_doc, strategic_comment, committee_date, strategic_risk,
                committee_name, committee_risks, committee_date,
                report, report_date, report_risks,
                name, position, key_points, interest_declared, interest_details,
                fraud_knowledge, fraud_details, risk_mgmt,
                platform, summary, risk_news,
                policy, comments, risk_policy,
                'Performed', 'No', 'No',
                audit_plan_name
            ))
        else:
            # Insert
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment] (
                    initiate_at, 
                    Audit_Plan_Name_carried_out_by, 
                    Audit_Plan_Name,
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Plan_Strategic_and_Legal Documents_document_title],
                    [Audit_Plan_comment],
                    [Audit_Plan_Strategic_and_Legal Documents_date_of_meeting],
                    [Audit_Plan_Strategic_and_Legal Documents_Risk_Identified],
                    [Audit_Plan_Committee_Meeting_Name],
                    [Audit_Plan_Committee_Meeting_Risk_Identified],
                    [Audit_Plan_Committee_Meeting_Date],
                    [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Report],
                    [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_date_of_meeting],
                    [Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Risk_Identified],
                    [Audit_Plan_Understanding_Management_Name],
                    [Audit_Plan_Understanding_Management_Position],
                    [Audit_Plan_Understanding_Management_Key_Points],
                    [Audit_Plan_Understanding_Management_Interest_Declared],
                    [Audit_Plan_Understanding_Management_Interest_Details],
                    [Audit_Plan_Understanding_Management_Knowledge_of_Fraud],
                    [Audit_Plan_Understanding_Management_Fraud_Details],
                    [Audit_Plan_Understanding_Management_Risk_Identified],
                    [Audit_Plan_Review_Local_News_Platform],
                    [Audit_Plan_Review_Local_News_Summary],
                    [Audit_Plan_Review_Local_News_Risk_Identified],
                    [Audit_Plan_Review_Departmental_Policies_Policy_Name],
                    [Audit_Plan_Review_Departmental_Policies_Comments],
                    [Audit_Plan_Review_Departmental_Policies_Risk_Identified],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at, 
                email, 
                audit_plan_name,
                'Risk-Based Audit Planning', 
                'Overall Understanding of the Municipality and Its Environment',
                strategic_doc, 
                strategic_comment, 
                committee_date, 
                strategic_risk,
                committee_name, 
                committee_risks, 
                committee_date,
                report, 
                report_date, 
                report_risks,
                name,
                position, 
                key_points, 
                interest_declared, 
                interest_details,
                fraud_knowledge, 
                fraud_details, 
                risk_mgmt,
                platform, 
                summary, 
                risk_news,
                policy, 
                comments, 
                risk_policy, 
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting Overall Understanding data:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def fetch_overall_understanding_record(email, audit_plan_name):
    """
    Fetch the existing record for 'Overall Understanding of the Municipality and Its Environment'
    for a given email and audit plan name.

    Returns:
        A dictionary of column names and values if found, otherwise None.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))

        row = cursor.fetchone()
        if row:
            columns = [desc[0] for desc in cursor.description]
            return dict(zip(columns, row))
        return None

    except Exception as e:
        print("Error fetching Overall Understanding record:", e)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()





def insert_risk_register_entry():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        initiate_at = datetime.now()
        audit_plan_name = request.form.get('Audit_Plan_Name')

        # Collect all form inputs
        risk_factor = ' || '.join(request.form.getlist('risk_factor[]'))
        afs = ' || '.join(request.form.getlist('afs[]'))
        aopo = ' || '.join(request.form.getlist('aopo[]'))
        compliance = ' || '.join(request.form.getlist('compliance[]'))
        assertions = ' || '.join(request.form.getlist('assertions[]'))
        root_cause = ' || '.join(request.form.getlist('root_cause[]'))
        impact = ' || '.join(request.form.getlist('impact[]'))
        likelihood = ' || '.join(request.form.getlist('likelihood[]'))
        risk_outcome_value = request.form.getlist('risk_outcome[]')[0] or '0'
        risk_rating = ' || '.join(request.form.getlist('risk_rating[]'))
        existing_controls = ' || '.join(request.form.getlist('existing_controls[]'))
        control_effectiveness = ' || '.join(request.form.getlist('control_effectiveness[]'))
        risk_owner = ' || '.join(request.form.getlist('risk_owner[]'))
        mitigating_actions = ' || '.join(request.form.getlist('mitigating_actions[]'))
        target_date_raw = request.form.getlist('target_date[]')[0]
        conclusion = ' || '.join(request.form.getlist('conclusion[]'))
        comment = request.form.get('comment', '')  # ✅ Included correctly

        # Parse risk outcome
        try:
            risk_outcome = int(risk_outcome_value)
        except (ValueError, TypeError):
            risk_outcome = 0

        if risk_outcome > 15:
            remark = "High"
        elif 7 <= risk_outcome <= 14:
            remark = "Medium"
        else:
            remark = "Low"

        target_date_obj = datetime.strptime(target_date_raw, "%Y-%m-%d") if target_date_raw else None

        # Check if record exists
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_Risk_Register]
            WHERE Audit_Plan_Name = ?
        """, (audit_plan_name,))
        exists = cursor.fetchone()[0]

        if exists:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_Risk_Register]
                SET
                  initiate_at = ?, 
        Audit_Plan_Name_carried_out_by = ?, 
        Audit_Plan_Category = ?,
        Audit_Plan_Sub_Category = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Factor] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_AFS] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_AOPO] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Compliance] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Assertions] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Root_Cause] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Impact] = ?,
        [Audit_Plan_Risk_Register_Likelihood] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Outcome] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Rating] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Existing_Controls] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Control_Effectiveness] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Owner] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Mitigating_Actions] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Target_Date] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Conclusion] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Comment] = ?,
        [Audit_Planning_Risk_Assessment_Risk_Register_Remark] = ?,
        [Audit_Plan_Sub_Category_Status] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE Audit_Plan_Name = ?
            """, (
          initiate_at, 
    email, 
    'Risk-Based Audit Planning', 
    'Risk Assessment (Risk Register)',
    risk_factor, 
    afs, 
    aopo, 
    compliance, 
    assertions, 
    root_cause,
    impact, 
    likelihood, 
    risk_outcome_value, 
    risk_rating,
    existing_controls, 
    control_effectiveness, 
    risk_owner,
    mitigating_actions, 
    target_date_obj, 
    conclusion, 
    comment, 
    remark,
    'Performed',
    'No',
    'No',
    audit_plan_name
            ))
        else:
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_Risk_Register] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Factor],
                    [Audit_Planning_Risk_Assessment_Risk_Register_AFS],
                    [Audit_Planning_Risk_Assessment_Risk_Register_AOPO],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Compliance],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Assertions],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Root_Cause],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Impact],
                    [Audit_Plan_Risk_Register_Likelihood],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Outcome],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Rating],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Existing_Controls],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Control_Effectiveness],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Risk_Owner],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Mitigating_Actions],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Target_Date],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Conclusion],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Comment],
                    [Audit_Planning_Risk_Assessment_Risk_Register_Remark],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at, 
                email, 
                audit_plan_name, 
                'Risk-Based Audit Planning',
                'Risk Assessment (Risk Register)', 
                risk_factor, 
                afs, 
                aopo, 
                compliance, 
                assertions,
                root_cause, 
                impact, 
                likelihood, 
                risk_outcome_value, 
                risk_rating, 
                existing_controls,
                control_effectiveness, 
                risk_owner, 
                mitigating_actions, 
                target_date_obj, 
                conclusion, 
                comment, 
                remark,    
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting risk register entry:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def fetch_risk_register_entry(email, audit_plan_name):
    """
    Fetch the existing Risk Register entry for a given email and audit plan name.

    Returns:
        A dictionary of column names and values if found, otherwise None.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_Risk_Register]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))

        row = cursor.fetchone()
        if row:
            columns = [desc[0] for desc in cursor.description]
            return dict(zip(columns, row))  # ✅ includes all columns, including comment
        return None

    except Exception as e:
        print("Error fetching Risk Register entry:", e)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()




def insert_annual_internal_audit_plan():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        initiate_at = datetime.now()

        audit_plan_name = request.form.get('Audit_Plan_Name')
        municipality_name = request.form.get('municipality_name')
        financial_year = request.form.get('financial_year')
        proposed_projects = request.form.get('proposed_audit_projects')
        reporting = request.form.get('reporting_and_communication')
        monitoring = request.form.get('monitoring_and_review')

        names = request.form.getlist('name[]')
        roles = request.form.getlist('role[]')
        experiences = request.form.getlist('experience[]')

        concatenated_names = "\n".join(names)
        concatenated_roles = "\n".join(roles)
        concatenated_experiences = "\n".join(experiences)

        # Fetch created_at and full name from Create_New_Plan
        cursor.execute("""
            SELECT created_at, created_by
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE [Audit_Plan_Name] = ?
        """, (audit_plan_name,))
        plan_row = cursor.fetchone()

        if not plan_row:
            print("Audit Plan not found in Create_New_Plan table")
            return False

        created_at, full_name = plan_row  # created_by is already full name

        # Check if a record exists using COUNT
        cursor.execute("""
            SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan]
            WHERE [Audit_Plan_Name] = ?
        """, (audit_plan_name,))
        count = cursor.fetchone()[0]

        if count > 0:
            # Get the actual ID to perform update
            cursor.execute("""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            existing_id = cursor.fetchone()[0]

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan]
                SET
                  [initiate_at] = ?,
        [Audit_Plan_Name_carried_out_by] = ?,
        [Audit_Plan_Name] = ?,
        [Audit_Plan_Category] = ?,
        [Audit_Plan_Sub_Category] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Municipality_Name] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Financial_Year] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Proposed_Audit_Projects] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Name] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Role] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Experience] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Reporting_and_Communication] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Monitoring_and_Review] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Prepared_by_Chief_Audit_Executive] = ?,
        [Audit_Plan_Annual_Internal_Audit_Plan_Prepared_by_Chief_Audit_Executive_date] = ?,
        [Audit_Plan_Sub_Category_Status] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_Manager] = ?,
        [Audit_Plan_Sub_Category_Send_to_audit_CAE] = ?
                WHERE id = ?
            """, (
          initiate_at,
    email,
    audit_plan_name,
    'Risk-Based Audit Planning',
    'Annual Internal Audit Plan',
    municipality_name,
    financial_year,
    proposed_projects,
    concatenated_names,
    concatenated_roles,
    concatenated_experiences,
    reporting,
    monitoring,
    full_name,
    created_at,
    'Performed',
    'No',
    'No',
    existing_id
            ))
        else:
            cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan] (
                    [initiate_at],
                    [Audit_Plan_Name_carried_out_by],
                    [Audit_Plan_Name],
                    [Audit_Plan_Category],
                    [Audit_Plan_Sub_Category],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Municipality_Name],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Financial_Year],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Proposed_Audit_Projects],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Name],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Role],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Experience],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Reporting_and_Communication],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Monitoring_and_Review],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Prepared_by_Chief_Audit_Executive],
                    [Audit_Plan_Annual_Internal_Audit_Plan_Prepared_by_Chief_Audit_Executive_date],
                    [Audit_Plan_Sub_Category_Status],
                    [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                    [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Risk-Based Audit Planning',
                'Annual Internal Audit Plan',
                municipality_name,
                financial_year,
                proposed_projects,
                concatenated_names,
                concatenated_roles,
                concatenated_experiences,
                reporting,
                monitoring,
                full_name,
                created_at,
                'Performed',
                'No',
                'No'
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating Annual Internal Audit Plan:", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def fetch_annual_internal_audit_plan(email, audit_plan_name):
    """
    Fetch the existing record for the 'Annual Internal Audit Plan'
    for a given email and audit plan name.

    Returns:
        A dictionary of column names and values if found, otherwise None.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT * FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))


        row = cursor.fetchone()
        if row:
            columns = [desc[0] for desc in cursor.description]
            return dict(zip(columns, row))
        return None

    except Exception as e:
        print("Error fetching Annual Internal Audit Plan record:", e)
        return None

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()




# def insert_audit_action_plan_upload():
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()

#         email = session.get('email')
#         initiate_at = datetime.now()

#         audit_plan_name = request.form.get('Audit_Plan_Name')
#         document_title = request.form.get('minute_titlet')

#         uploaded_file = request.files.get('file')
#         file_data = uploaded_file.read() if uploaded_file else None
#         original_filename = uploaded_file.filename if uploaded_file else None

#         # Insert a new record every time with all 14 values
#         cursor.execute("""
#             INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Audit_Action_Plan_Upload] (
#                 [initiate_at],
#                 [Audit_Plan_Name_carried_out_by],
#                 [Audit_Plan_Name],
#                 [Audit_Plan_Category],
#                 [Audit_Plan_Sub_Category],
#                 [Audit_Planning_Audit_Action_Plan_Upload_Document_Title],
#                 [Audit_Planning_Audit_Action_Plan_Upload_Document_Upload],
#                 [Audit_Planning_Audit_Action_Plan_Upload_original_filename],
#                 [Audit_Plan_Reviewed_by_senior_auditor],
#                 [Audit_Plan_Reviewed_by_audit_manager],
#                 [Audit_Plan_Sub_Category_Status],
#                 [Audit_Plan_Sub_Category_Send_to_audit_Manager],
#                 [Audit_Plan_Sub_Category_Send_to_audit_CAE],
#                 [Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager]
#             )
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#         """, (
#             initiate_at,
#             email,
#             audit_plan_name,
#             'Risk-Based Audit Planning',
#             'Audit Action Plan (Upload)',
#             document_title,
#             file_data,
#             original_filename,
#             'Performed',
#             'No',
#             'No',
#             'No',
#             'No',  # <-- This was missing
#             'No'   # <-- For [Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager]
#         ))


#         conn.commit()
#         return True

#     except Exception as e:
#         print("Error inserting audit action plan upload:", e)
#         return False

#     finally:
#         if cursor:
#             cursor.close()
#         if conn:
#             conn.close()









def insert_audit_action_plan_upload():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        email = session.get('email')
        initiate_at = datetime.now()

        audit_plan_name = request.form.get('Audit_Plan_Name')
        document_title = request.form.get('minute_titlet')

        uploaded_file = request.files.get('file')
        file_data = uploaded_file.read() if uploaded_file else None
        original_filename = uploaded_file.filename if uploaded_file else None

        # Step 1: Check if record exists using COUNT
        # cursor.execute("""
        #     SELECT COUNT(*) FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #     WHERE [Audit_Plan_Name] = ? 
        # """, (audit_plan_name))
        # count = cursor.fetchone()[0]

        # if count > 0:
        #     # Step 2: Fetch ID for update
        #     cursor.execute("""
        #         SELECT id FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #         WHERE [Audit_Plan_Name] = ? 
        #     """, (audit_plan_name))
        #     existing_id = cursor.fetchone()[0]

        #     # Step 3: Update existing record
        #     cursor.execute("""
        #         UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        #         SET
        #             [Audit_Plan_Name_carried_out_by] = ?,
        #             [Audit_Planning_Committee_Meeting_Minutes_Document_Upload] = ?,
        #             [Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename] = ?,
        #             [initiate_at] = ?
        #         WHERE id = ?
        #     """, (
        #         email,
        #         file_data,
        #         original_filename,
        #         initiate_at,
        #         existing_id
        #     ))
        # else:
            # Step 4: Insert new record
        cursor.execute("""
                INSERT INTO [AuditPlanningDatabase].[dbo].[Audit_Planning_Audit_Action_Plan_Upload] (
                          [initiate_at],
                            [Audit_Plan_Name_carried_out_by],
                            [Audit_Plan_Name],
                            [Audit_Plan_Category],
                            [Audit_Plan_Sub_Category],
                            [Audit_Planning_Audit_Action_Plan_Upload_Document_Title],
                            [Audit_Planning_Audit_Action_Plan_Upload_Document_Upload],
                            [Audit_Planning_Audit_Action_Plan_Upload_original_filename],
                            [Audit_Plan_Reviewed_by_senior_auditor],
                            [Audit_Plan_Reviewed_by_audit_manager],
                            [Audit_Plan_Sub_Category_Status],
                            [Audit_Plan_Sub_Category_Send_to_audit_Manager],
                            [Audit_Plan_Sub_Category_Send_to_audit_CAE]
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                initiate_at,
                email,
                audit_plan_name,
                'Risk-Based Audit Planning',
                'Audit Action Plan (Upload)',
                document_title,
                file_data,
                original_filename,
                'No',
                'No',
                'Performed',
                'No',
                'No'
                
            ))

        conn.commit()
        return True

    except Exception as e:
        print("Error inserting or updating Audit Action Plan (Upload):", e)
        return False

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()






            
def fetch_audit_action_plan_uploads(email, audit_plan_name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                id,
                Audit_Planning_Audit_Action_Plan_Upload_Document_Title,
                Audit_Planning_Audit_Action_Plan_Upload_original_filename
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Audit_Action_Plan_Upload]
            WHERE Audit_Plan_Name_carried_out_by = ? AND Audit_Plan_Name = ?
        """, (email, audit_plan_name))

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    except Exception as e:
        print("Error fetching uploaded documents:", e)
        return []

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


   
   
   
            
