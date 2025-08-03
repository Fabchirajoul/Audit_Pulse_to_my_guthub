from db_utils import get_db_connection


# 1. Strategic documents
def fetch_strategic_documents_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id]
            ,[initiate_at]
            ,[Audit_Plan_Name_carried_out_by]
            ,[Audit_Plan_Name]
            ,[Audit_Plan_Category]
            ,[Audit_Plan_Sub_Category]
            ,[Audit_Planning_Strategic_Documents_Upload_Document_Title]
            ,[Audit_Planning_Strategic_Documents_Document_Upload]
            ,[Audit_Planning_Strategic_Documents_Document_Upload_original_filename]
            ,[Audit_Planning_Strategic_Documents_Reviewed_by_senior_auditor]
            ,[Audit_Planning_Strategic_Documents_Reviewed_by_audit_manager]
            ,[Audit_Plan_Sub_Category_Status]
            ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
            ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Strategic_Documents]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records


# 2. Minutes and committe meeting
def fetch_committee_meeting_minutes_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id],
            [initiate_at],
            [Audit_Plan_Name_carried_out_by],
            [Audit_Plan_Name],
            [Audit_Plan_Category],
            [Audit_Plan_Sub_Category],
            [Audit_Planning_Committee_Meeting_Minutes_Upload_Document_Title],
            [Audit_Planning_Committee_Meeting_Minutes_Document_Upload],
            [Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename],
            [Audit_Planning_Committee_Meeting_Minutes_Reviewed_by_senior_auditor],
            [Audit_Planning_Committee_Meeting_Minutes_Reviewed_by_audit_manager],
            [Audit_Plan_Sub_Category_Status],
            [Audit_Plan_Sub_Category_Send_to_audit_Manager],
            [Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Committee_Meeting_Minutes]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records


# 3. Fraud Reports and Whistle Blowing
def fetch_reports_and_whistle_blowing_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id]
            ,[initiate_at]
            ,[Audit_Plan_Name_carried_out_by]
            ,[Audit_Plan_Name]
            ,[Audit_Plan_Category]
            ,[Audit_Plan_Sub_Category]
            ,[Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Upload_Document_Title]
            ,[Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload]
            ,[Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload_original_filename]
            ,[Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Reviewed_by_senior_auditor]
            ,[Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Reviewed_by_audit_manager]
            ,[Audit_Plan_Sub_Category_Status]
            ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
            ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Fraud_Reports_and_Whistle_Blowing]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records


# 4. Policies
def fetch_policies_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id]
            ,[initiate_at]
            ,[Audit_Plan_Name_carried_out_by]
            ,[Audit_Plan_Name]
            ,[Audit_Plan_Category]
            ,[Audit_Plan_Sub_Category]
            ,[Audit_Planning_Policies_Upload_Document_Title]
            ,[Audit_Planning_Policies_Document_Upload]
            ,[Audit_Planning_Policies_Document_Upload_original_filename]
            ,[Audit_Planning_Policies_Reviewed_by_senior_auditor]
            ,[Audit_Planning_Policies_Reviewed_by_audit_manager]
            ,[Audit_Plan_Sub_Category_Status]
            ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
            ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Policies]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records

# 5. Prior Year Annual Financial Statements
def fetch_prior_year_annual_financial_statements_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id]
            ,[initiate_at]
            ,[Audit_Plan_Name_carried_out_by]
            ,[Audit_Plan_Name]
            ,[Audit_Plan_Category]
            ,[Audit_Plan_Sub_Category]
            ,[Audit_Planning_Prior_Year_Annual_Financial_Statements_Upload_Document_Title]
            ,[Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload]
            ,[Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload_original_filename]
            ,[Audit_Planning_Prior_Year_Annual_Financial_Statements_Reviewed_by_senior_auditor]
            ,[Audit_Planning_Prior_Year_Annual_Financial_Statements_Reviewed_by_audit_manager]
            ,[Audit_Plan_Sub_Category_Status]
            ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
            ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Prior_Year_Annual_Financial_Statements]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records


# <!-- B) Component Audit Planning and Communication-->
#  <!--1. Audit Team-->
def fetch_audit_team_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
        [id]
        ,[initiate_at]
        ,[Audit_Plan_Name_carried_out_by]
        ,[Audit_Plan_Name]
        ,[Audit_Plan_Category]
        ,[Audit_Plan_Sub_Category]
        ,[Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title]
        ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload]
        ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename]
        ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor]
        ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager]
        ,[Audit_Plan_Sub_Category_Status]
        ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
        ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records

#  <!--2. Engagement Letters-->
def fetch_engagement_letters_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
        [id]
      ,[initiate_at]
      ,[Audit_Plan_Name_carried_out_by]
      ,[Audit_Plan_Name]
      ,[Audit_Plan_Category]
      ,[Audit_Plan_Sub_Category]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager]
      ,[Audit_Plan_Sub_Category_Status]
      ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
      ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records

# 3. Minutes and meeting report
def fetch_comppnent_audit_minutes_and_meeting_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
        [id]
      ,[initiate_at]
      ,[Audit_Plan_Name_carried_out_by]
      ,[Audit_Plan_Name]
      ,[Audit_Plan_Category]
      ,[Audit_Plan_Sub_Category]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Upload_Document_Title]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Document_Upload_original_filename]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_senior_auditor]
      ,[Audit_Planning_Component_Audit_Planning_and_Communication_Reviewed_by_audit_manager]
      ,[Audit_Plan_Sub_Category_Status]
      ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
      ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records




#  <!-- C) Risk-Based Audit Planning-->
#  <!--1. Annual Internal Audit Plan-->
def fetch_annual_internal_audit_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id],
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
            [Audit_Plan_Annual_Internal_Audit_Plan_Reviewed_and_Recommended],
            [Audit_Plan_Annual_Internal_Audit_Plan_Reviewed_and_Recommended_date],
            [Audit_Plan_Annual_Internal_Audit_Plan_Approved_by_Audit_Committee_Chair],
            [Audit_Plan_Annual_Internal_Audit_Plan_Approved_by_Audit_Committee_Chair_date],
            [Audit_Plan_Reviewed_by_senior_auditor],
            [Audit_Plan_Reviewed_by_audit_manager],
            [Audit_Plan_Sub_Category_Status],
            [Audit_Plan_Sub_Category_Send_to_audit_Manager],
            [Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Annual_Internal_Audit_Plan]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ?
        ORDER BY [id] DESC
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    raw_records = cursor.fetchall()

    processed_records = []
    for row in raw_records:
        record = dict(zip(columns, row))

        # Split staff fields by newlines or double spaces
        names = record['Audit_Plan_Annual_Internal_Audit_Plan_Name'].splitlines()
        roles = record['Audit_Plan_Annual_Internal_Audit_Plan_Role'].splitlines()
        experiences = record['Audit_Plan_Annual_Internal_Audit_Plan_Experience'].splitlines()

        # Zip into structured resource rows
        resources = []
        for i in range(max(len(names), len(roles), len(experiences))):
            resources.append({
                'name': names[i] if i < len(names) else '',
                'role': roles[i] if i < len(roles) else '',
                'experience': experiences[i] if i < len(experiences) else ''
            })

        record['resources'] = resources
        processed_records.append(record)

    cursor.close()
    conn.close()
    return processed_records


#   <!--2. Audit Action Plan (Upload)-->
def fetch_audit_action_plan_upload_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
        [id]
      ,[initiate_at]
      ,[Audit_Plan_Name_carried_out_by]
      ,[Audit_Plan_Name]
      ,[Audit_Plan_Category]
      ,[Audit_Plan_Sub_Category]
      ,[Audit_Planning_Audit_Action_Plan_Upload_Document_Title]
      ,[Audit_Planning_Audit_Action_Plan_Upload_Document_Upload]
      ,[Audit_Planning_Audit_Action_Plan_Upload_original_filename]
      ,[Audit_Plan_Reviewed_by_senior_auditor]
      ,[Audit_Plan_Reviewed_by_audit_manager]
      ,[Audit_Plan_Sub_Category_Status]
      ,[Audit_Plan_Sub_Category_Send_to_audit_Manager]
      ,[Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Audit_Action_Plan_Upload]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ? ORDER BY [id] DESC 
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    records = [dict(zip(columns, row)) for row in cursor.fetchall()]

    cursor.close()
    conn.close()

    return records

# <!--3. Overall Understanding of the Municipality and Its Environment-->
def fetch_overal_understanding_for_municiplaity_environment_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    from datetime import datetime
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id],
            [initiate_at],
            [Audit_Plan_Name_carried_out_by],
            [Audit_Plan_Name],
            [Audit_Plan_Category],
            [Audit_Plan_Sub_Category],
            [Audit_Plan_Strategic_and_Legal Documents_document_title],
            [Audit_Plan_comment],
            [Audit_Plan_Strategic_and_Legal Documents_date_of_meeting],
            [Audit_Plan_Strategic_and_Legal Documents_Risk_Identified],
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
            [Audit_Plan_Committee_Meeting_Name],
            [Audit_Plan_Committee_Meeting_Risk_Identified],
            [Audit_Plan_Committee_Meeting_Date],
            [Audit_Plan_Reviewed_by_senior_auditor],
            [Audit_Plan_Reviewed_by_audit_manager],
            [Audit_Plan_Sub_Category_Status],
            [Audit_Plan_Sub_Category_Send_to_audit_Manager],
            [Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Overall_Understanding_of_the_Municipality_and_Its_Environment]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ?
        ORDER BY [id] DESC
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    raw_records = cursor.fetchall()

    processed_records = []
    for row in raw_records:
        record = dict(zip(columns, row))

        def split(field):
            val = record.get(field)
            if isinstance(val, datetime):
                return [val.strftime('%Y-%m-%d')]
            if isinstance(val, str):
                return [v.strip() for v in val.split('||')]
            return []

        # Section A
        document = split('Audit_Plan_Strategic_and_Legal Documents_document_title')
        comment = split('Audit_Plan_comment')
        risk_identified = split('Audit_Plan_Strategic_and_Legal Documents_Risk_Identified')

        # Section B - split name and risk, but NOT date
        committee_name = split('Audit_Plan_Committee_Meeting_Name')
        committee_risk = split('Audit_Plan_Committee_Meeting_Risk_Identified')
        raw_committee_date = record.get('Audit_Plan_Committee_Meeting_Date')
        formatted_committee_date = raw_committee_date.strftime('%Y-%m-%d') if isinstance(raw_committee_date, datetime) else (raw_committee_date or '')

        # Section C
        prior_report = split('Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Report')
        report_risk_identified = split('Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_Risk_Identified')
        report_date = record.get('Audit_Plan_Prior_Year_Management_Reports_and_Auditors_Report_date_of_meeting')
        report_date_str = report_date.strftime('%Y-%m-%d') if isinstance(report_date, datetime) else (report_date or '')

        # Section D
        management_name = split('Audit_Plan_Understanding_Management_Name')
        management_position = split('Audit_Plan_Understanding_Management_Position')
        management_key_points = split('Audit_Plan_Understanding_Management_Key_Points')
        management_interest_declared = split('Audit_Plan_Understanding_Management_Interest_Declared')
        management_interest_details = split('Audit_Plan_Understanding_Management_Interest_Details')
        management_knowledge_of_fraud = split('Audit_Plan_Understanding_Management_Knowledge_of_Fraud')
        management_fraud_details = split('Audit_Plan_Understanding_Management_Fraud_Details')
        management_risk_identified = split('Audit_Plan_Understanding_Management_Risk_Identified')

        # Section E
        news_platform = split('Audit_Plan_Review_Local_News_Platform')
        local_news_summary = split('Audit_Plan_Review_Local_News_Summary')
        news_risk_identified = split('Audit_Plan_Review_Local_News_Risk_Identified')

        # Section F
        departmental_policies_policy_name = split('Audit_Plan_Review_Departmental_Policies_Policy_Name')
        departmental_policies_comments = split('Audit_Plan_Review_Departmental_Policies_Comments')
        policies_risk_identified = split('Audit_Plan_Review_Departmental_Policies_Risk_Identified')

        # Pack into rows
        resources = []
        max_rows = max(
                len(document), len(comment), len(risk_identified),
    len(prior_report), len(report_risk_identified),
    len(management_name), len(management_position), len(management_key_points),
    len(management_interest_declared), len(management_interest_details),
    len(management_knowledge_of_fraud), len(management_fraud_details), len(management_risk_identified),
    len(news_platform), len(local_news_summary),  # ONLY these two for section E
    len(departmental_policies_policy_name), len(departmental_policies_comments),  # ONLY these two for section F
    len(committee_name), len(committee_risk)
        )

        for i in range(max_rows):
            resources.append({
                'document': document[i] if i < len(document) else '',
                'comment': comment[i] if i < len(comment) else '',
                'risk_identified': risk_identified[i] if i < len(risk_identified) else '',
                'committee_name': committee_name[i] if i < len(committee_name) else '',
                'committee_risk': committee_risk[i] if i < len(committee_risk) else '',
                'committee_date': formatted_committee_date,  # single shared date
                'prior_report': prior_report[i] if i < len(prior_report) else '',
                'report_risk_identified': report_risk_identified[i] if i < len(report_risk_identified) else '',
                'report_date': report_date_str,
                'management_name': management_name[i] if i < len(management_name) else '',
                'management_position': management_position[i] if i < len(management_position) else '',
                'management_key_points': management_key_points[i] if i < len(management_key_points) else '',
                'management_interest_declared': management_interest_declared[i] if i < len(management_interest_declared) else '',
                'management_interest_details': management_interest_details[i] if i < len(management_interest_details) else '',
                'management_knowledge_of_fraud': management_knowledge_of_fraud[i] if i < len(management_knowledge_of_fraud) else '',
                'management_fraud_details': management_fraud_details[i] if i < len(management_fraud_details) else '',
                'management_risk_identified': management_risk_identified[i] if i < len(management_risk_identified) else '',
                'news_platform': news_platform[i] if i < len(news_platform) else '',
                'local_news_summary': local_news_summary[i] if i < len(local_news_summary) else '',
                'news_risk_identified': news_risk_identified[i] if i < len(news_risk_identified) else '',
                'departmental_policies_policy_name': departmental_policies_policy_name[i] if i < len(departmental_policies_policy_name) else '',
                'departmental_policies_comments': departmental_policies_comments[i] if i < len(departmental_policies_comments) else '',
                'policies_risk_identified': policies_risk_identified[i] if i < len(policies_risk_identified) else '',
            })

        record['resources'] = resources
        processed_records.append(record)

    cursor.close()
    conn.close()
    return processed_records


#    <!--4. Risk Assessment (Risk Register)-->
def fetch_risk_assessment_risk_register_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    from datetime import datetime
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 
            [id],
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
            [Audit_Planning_Risk_Assessment_Risk_RegisterReviewed_by_senior_auditor],
            [Audit_Planning_Risk_Assessment_Risk_Register_Reviewed_by_audit_manager],
            [Audit_Plan_Sub_Category_Status],
            [Audit_Plan_Sub_Category_Send_to_audit_Manager],
            [Audit_Plan_Sub_Category_Send_to_audit_CAE]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Risk_Assessment_Risk_Register]
        WHERE [Audit_Plan_Name] = ?
          AND [Audit_Plan_Category] = ?
          AND [Audit_Plan_Sub_Category] = ?
        ORDER BY [id] DESC
    """, (audit_plan_name, audit_plan_category, audit_plan_sub_category))

    columns = [column[0] for column in cursor.description]
    raw_records = cursor.fetchall()

    processed_records = []
    for row in raw_records:
        record = dict(zip(columns, row))

        def split_clean(val):
            return [v.strip() for v in val.split('||')] if isinstance(val, str) else []

        Risk_Register_Factor = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Risk_Factor'])
        AFS = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_AFS'])
        Compliance = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Compliance'])
        AOPO = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_AOPO'])
        Assertions = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Assertions'])
        Root_Cause = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Root_Cause'])
        Impact = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Impact'])
        Likelihood = split_clean(record['Audit_Plan_Risk_Register_Likelihood'])
        Risk_Outcome = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Risk_Outcome'])
        Risk_Rating = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Risk_Rating'])
        Existing_Controls = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Existing_Controls'])
        Control_Effectiveness = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Control_Effectiveness'])
        Risk_Owner = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Risk_Owner'])
        Mitigating_Actions = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Mitigating_Actions'])
        Register_Conclusion = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Conclusion'])
        # Register_Comment = split_clean(record['Audit_Planning_Risk_Assessment_Risk_Register_Comment'])
        original_comment = record.get('Audit_Planning_Risk_Assessment_Risk_Register_Comment', '')
        Register_Comment = split_clean(original_comment)
        record['original_comment'] = original_comment


        # Handle Target_Date: supports both datetime and '||'-separated strings
        td = record['Audit_Planning_Risk_Assessment_Risk_Register_Target_Date']
        if isinstance(td, str):
            Target_Date = [v.strip() for v in td.split('||')]
        elif isinstance(td, datetime):
            Target_Date = [td.strftime('%Y-%m-%d')]
        else:
            Target_Date = []

        # Assemble rows
        max_len = max(len(Risk_Register_Factor), len(AFS), len(Compliance), len(AOPO), len(Assertions), len(Root_Cause),
                      len(Impact), len(Likelihood), len(Risk_Outcome), len(Risk_Rating), len(Existing_Controls),
                      len(Control_Effectiveness), len(Risk_Owner), len(Mitigating_Actions),
                      len(Target_Date), len(Register_Conclusion), len(Register_Comment))

        resources = []
        for i in range(max_len):
            resources.append({
                'Risk_Register_Factor': Risk_Register_Factor[i] if i < len(Risk_Register_Factor) else '',
                'AFS': AFS[i] if i < len(AFS) else '',
                'Compliance': Compliance[i] if i < len(Compliance) else '',
                'Assertions': Assertions[i] if i < len(Assertions) else '',
                'AOPO': AOPO[i] if i < len(AOPO) else '',
                'Root_Cause': Root_Cause[i] if i < len(Root_Cause) else '',
                'Impact': Impact[i] if i < len(Impact) else '',
                'Likelihood': Likelihood[i] if i < len(Likelihood) else '',
                'Risk_Outcome': Risk_Outcome[i] if i < len(Risk_Outcome) else '',
                'Risk_Rating': Risk_Rating[i] if i < len(Risk_Rating) else '',
                'Existing_Controls': Existing_Controls[i] if i < len(Existing_Controls) else '',
                'Control_Effectiveness': Control_Effectiveness[i] if i < len(Control_Effectiveness) else '',
                'Risk_Owner': Risk_Owner[i] if i < len(Risk_Owner) else '',
                'Mitigating_Actions': Mitigating_Actions[i] if i < len(Mitigating_Actions) else '',
                'Target_Date': Target_Date[i] if i < len(Target_Date) else '',
                'Register_Conclusion': Register_Conclusion[i] if i < len(Register_Conclusion) else '',
                'Register_Comment': Register_Comment[i] if i < len(Register_Comment) else ''
            })

        record['resources'] = resources
        processed_records.append(record)

    cursor.close()
    conn.close()
    return processed_records



# 
def fetch_risk_assessment_and_resoinse_assession_for_signing(audit_plan_name, audit_plan_category, audit_plan_sub_category):
    from datetime import datetime
    conn = get_db_connection()
    cursor = conn.cursor()

    subcategories = [
        "Risk assessment per assertion",
        "Detailed audit plan",
        "Evaluation of internal controls",
        "Revised risk assessment and detailed audit plan"
    ]

    if audit_plan_sub_category not in subcategories:
        return []

    def split_clean(val):
        return [v.strip() for v in val.split('||')] if isinstance(val, str) else []

    # Fetch rows from the 4 relevant tables
    def fetch_one_row(table):
        cursor.execute(f"""
            SELECT TOP 1 * FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE [Audit_Plan_Name] = ? AND [Audit_Plan_Category] = ?
            ORDER BY [id] DESC
        """, (audit_plan_name, audit_plan_category))
        row = cursor.fetchone()
        columns = [desc[0] for desc in cursor.description] if row else []
        return dict(zip(columns, row)) if row else {}

    assertion = fetch_one_row("Audit_Planning_Risk_Assessment_and_Response_assertion")
    detail = fetch_one_row("Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan")
    evaluation = fetch_one_row("Audit_Planning_Risk_Assessment_and_Response_Evaluation")
    revised = fetch_one_row("Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment")

    # Combine all fields into one record
    record = {**assertion, **detail, **evaluation, **revised}

    # Extract and split fields
    APAA = split_clean(record.get('Audit_Planning_assertion_Assertion'))
    APARFI = split_clean(record.get('Audit_Planning_assertion_Risk_factors_identified'))
    APAConsideration = split_clean(record.get('Audit_Planning_assertion_Consideration'))
    APAReason = split_clean(record.get('Audit_Planning_assertion_Reason'))
    APAMagnitiude = split_clean(record.get('Audit_Planning_assertion_Magnitude'))
    APALikelihood = split_clean(record.get('Audit_Planning_assertion_Likelihood'))
    APACombined = split_clean(record.get('Audit_Planning_assertion_Combined'))
    APAOAssessment = split_clean(record.get('Audit_Planning_assertion_Overall_assessment'))
    APAAssessionReason = split_clean(record.get('Audit_Planning_assertion_Reasons'))

    evalaution_direct = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Direct'))
    evaluation_indirect = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Risk_factors_Indirect'))
    evalaution_control_appropriate = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Control_Appropriate'))
    evalaution_assertion_why = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Why'))
    evaluation_implemented_control = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Implemented_Control'))
    evaluation_Record_of_workdone = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Record_of_workdone'))
    evaluation_control_deficiencies = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_control_deficiencies'))
    evaluation_Overall_Conclude = split_clean(record.get('Audit_Planning_Risk_assessment_per_assertion_Overall_Conclude'))
    evaluation_assertion_Reasons = split_clean(record.get('Audit_Planning_assertion_Reasons'))

    Detail_plan_Required = split_clean(record.get('Audit_Planning_Detailed_audit_plan_Required'))
    Detail_plan_ToC = split_clean(record.get('Audit_Planning_Detailed_audit_plan_ToC'))
    Detail_plan_SAP = split_clean(record.get('Audit_Planning_Detailed_audit_plan_SAP'))
    Detail_plan_SToD = split_clean(record.get('Audit_Planning_Detailed_audit_plan_SToD'))
    Detail_plan_Unknown = split_clean(record.get('Audit_Planning_Detailed_audit_plan_Unknown'))
    Detail_plan_Timing = split_clean(record.get('Audit_Planning_Detailed_audit_plan_Timing'))
    Detail_ToC_Link = split_clean(record.get('Audit_Planning_Detailed_audit_plan_ToC_Link'))
    Detail_SAP_Link = split_clean(record.get('Audit_Planning_Detailed_audit_plan_SAP_Link'))
    Detail_SToD_Link = split_clean(record.get('Audit_Planning_Detailed_audit_plan_SToD_Link'))

    Revised_Reason_for_revision = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Reason_for_revision'))
    Revised_Require_Audit = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Require_Audit'))
    Revised_Why = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Why'))
    Revised_Magnitude = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Magnitude'))
    Revised_Likelihood = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Likelihood'))
    Revised_Combined = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Combined'))
    Revised_Overall_assessment = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Overall_assessment'))
    Revised_assessment_Required = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Required'))
    Revised_assessment_TOC = split_clean(record.get('Audit_Planning_Revised_risk_assessment_TOC'))
    Revised_assessment_SAP = split_clean(record.get('Audit_Planning_Revised_risk_assessment_SAP'))
    Revised_assessment_SToD = split_clean(record.get('Audit_Planning_Revised_risk_assessment_SToD'))
    Revised_assessment_Timing = split_clean(record.get('Audit_Planning_Revised_risk_assessment_Timing'))
    Revised_TOC_Link = split_clean(record.get('Audit_Planning_Revised_risk_assessment_TOC_Link'))
    Revised_SAP_Link = split_clean(record.get('Audit_Planning_Revised_risk_assessment_SAP_Link'))
    Revised_SToD_Link = split_clean(record.get('Audit_Planning_Revised_risk_assessment_SToD_Link'))

    max_len = max(
        len(APAA), len(APARFI), len(APAConsideration), len(APAReason), len(APAMagnitiude),
        len(APALikelihood), len(APACombined), len(APAOAssessment), len(APAAssessionReason),
        len(evalaution_direct), len(evaluation_indirect), len(evalaution_control_appropriate),
        len(evalaution_assertion_why), len(evaluation_implemented_control),
        len(evaluation_Record_of_workdone), len(evaluation_control_deficiencies),
        len(evaluation_Overall_Conclude), len(evaluation_assertion_Reasons),
        len(Detail_plan_Required), len(Detail_plan_ToC), len(Detail_plan_SAP),
        len(Detail_plan_SToD), len(Detail_plan_Unknown), len(Detail_plan_Timing),
        len(Detail_ToC_Link), len(Detail_SAP_Link), len(Detail_SToD_Link),
        len(Revised_Reason_for_revision), len(Revised_Require_Audit), len(Revised_Why),
        len(Revised_Magnitude), len(Revised_Likelihood), len(Revised_Combined),
        len(Revised_Overall_assessment), len(Revised_assessment_Required),
        len(Revised_assessment_TOC), len(Revised_assessment_SAP),
        len(Revised_assessment_SToD), len(Revised_assessment_Timing),
        len(Revised_TOC_Link), len(Revised_SAP_Link), len(Revised_SToD_Link)
    )

    resources = []
    for i in range(max_len):
        resources.append({
            'APAA': APAA[i] if i < len(APAA) else '',
            'APARFI': APARFI[i] if i < len(APARFI) else '',
            'APAConsideration': APAConsideration[i] if i < len(APAConsideration) else '',
            'APAReason': APAReason[i] if i < len(APAReason) else '',
            'APAMagnitiude': APAMagnitiude[i] if i < len(APAMagnitiude) else '',
            'APALikelihood': APALikelihood[i] if i < len(APALikelihood) else '',
            'APACombined': APACombined[i] if i < len(APACombined) else '',
            'APAOAssessment': APAOAssessment[i] if i < len(APAOAssessment) else '',
            'APAAssessionReason': APAAssessionReason[i] if i < len(APAAssessionReason) else '',
            'evalaution_direct': evalaution_direct[i] if i < len(evalaution_direct) else '',
            'evaluation_indirect': evaluation_indirect[i] if i < len(evaluation_indirect) else '',
            'evalaution_control_appropriate': evalaution_control_appropriate[i] if i < len(evalaution_control_appropriate) else '',
            'evalaution_assertion_why': evalaution_assertion_why[i] if i < len(evalaution_assertion_why) else '',
            'evaluation_implemented_control': evaluation_implemented_control[i] if i < len(evaluation_implemented_control) else '',
            'evaluation_Record_of_workdone': evaluation_Record_of_workdone[i] if i < len(evaluation_Record_of_workdone) else '',
            'evaluation_control_deficiencies': evaluation_control_deficiencies[i] if i < len(evaluation_control_deficiencies) else '',
            'evaluation_Overall_Conclude': evaluation_Overall_Conclude[i] if i < len(evaluation_Overall_Conclude) else '',
            'evaluation_assertion_Reasons': evaluation_assertion_Reasons[i] if i < len(evaluation_assertion_Reasons) else '',
            'Detail_plan_Required': Detail_plan_Required[i] if i < len(Detail_plan_Required) else '',
            'Detail_plan_ToC': Detail_plan_ToC[i] if i < len(Detail_plan_ToC) else '',
            'Detail_plan_SAP': Detail_plan_SAP[i] if i < len(Detail_plan_SAP) else '',
            'Detail_plan_SToD': Detail_plan_SToD[i] if i < len(Detail_plan_SToD) else '',
            'Detail_plan_Unknown': Detail_plan_Unknown[i] if i < len(Detail_plan_Unknown) else '',
            'Detail_plan_Timing': Detail_plan_Timing[i] if i < len(Detail_plan_Timing) else '',
            'Detail_ToC_Link': Detail_ToC_Link[i] if i < len(Detail_ToC_Link) else '',
            'Detail_SAP_Link': Detail_SAP_Link[i] if i < len(Detail_SAP_Link) else '',
            'Detail_SToD_Link': Detail_SToD_Link[i] if i < len(Detail_SToD_Link) else '',
            'Revised_Reason_for_revision': Revised_Reason_for_revision[i] if i < len(Revised_Reason_for_revision) else '',
            'Revised_Require_Audit': Revised_Require_Audit[i] if i < len(Revised_Require_Audit) else '',
            'Revised_Why': Revised_Why[i] if i < len(Revised_Why) else '',
            'Revised_Magnitude': Revised_Magnitude[i] if i < len(Revised_Magnitude) else '',
            'Revised_Likelihood': Revised_Likelihood[i] if i < len(Revised_Likelihood) else '',
            'Revised_Combined': Revised_Combined[i] if i < len(Revised_Combined) else '',
            'Revised_Overall_assessment': Revised_Overall_assessment[i] if i < len(Revised_Overall_assessment) else '',
            'Revised_assessment_Required': Revised_assessment_Required[i] if i < len(Revised_assessment_Required) else '',
            'Revised_assessment_TOC': Revised_assessment_TOC[i] if i < len(Revised_assessment_TOC) else '',
            'Revised_assessment_SAP': Revised_assessment_SAP[i] if i < len(Revised_assessment_SAP) else '',
            'Revised_assessment_SToD': Revised_assessment_SToD[i] if i < len(Revised_assessment_SToD) else '',
            'Revised_assessment_Timing': Revised_assessment_Timing[i] if i < len(Revised_assessment_Timing) else '',
            'Revised_TOC_Link': Revised_TOC_Link[i] if i < len(Revised_TOC_Link) else '',
            'Revised_SAP_Link': Revised_SAP_Link[i] if i < len(Revised_SAP_Link) else '',
            'Revised_SToD_Link': Revised_SToD_Link[i] if i < len(Revised_SToD_Link) else ''
        })

    cursor.close()
    conn.close()

    return [{'resources': resources, 'Audit_Plan_Name': audit_plan_name, 'Audit_Plan_Category': audit_plan_category, 'Audit_Plan_Sub_Category': audit_plan_sub_category}]










