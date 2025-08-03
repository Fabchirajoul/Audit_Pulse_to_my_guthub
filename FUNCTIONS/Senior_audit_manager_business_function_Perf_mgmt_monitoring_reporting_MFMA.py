from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection



def insert_auditee_into_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Perf mgmt monitoring reporting - MFMA"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring"
    ]

    for table in target_tables:
        try:
            # Check if the record exists
            cursor.execute(f"""
                SELECT id FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE Audit_Plan_Name = ?
            """, (audit_plan_name,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute(f"""
                    UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                    SET
                        Audit_Plan_Name_carried_out_by = ?,
                        Audit_Plan_Category = ?,
                        Audit_Plan_Sub_Category = ?,
                        Audit_Plan_Auditee = ?,
                        Audit_Plan_Period_End = ?,
                        Audit_Plan_date = ?,
                        Audit_Plan_WP_Reference = ?,
                        Audit_Plan_Sub_Category_Status = ?
                    WHERE Audit_Plan_Name = ?
                """, (
                    carried_out_by, category, sub_category,
                    auditee, period_end, date, wp_ref, status,
                    audit_plan_name
                ))
            else:
                cursor.execute(f"""
                    INSERT INTO [AuditPlanningDatabase].[dbo].[{table}] (
                        initiate_at, Audit_Plan_Name_carried_out_by, Audit_Plan_Name,
                        Audit_Plan_Category, Audit_Plan_Sub_Category,
                        Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date,
                        Audit_Plan_WP_Reference, Audit_Plan_Sub_Category_Status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    initiated_at, carried_out_by, audit_plan_name,
                    category, sub_category,
                    auditee, period_end, date, wp_ref, status
                ))
        except Exception as e:
            print(f"[ERROR] Failed for table {table}: {str(e)}")  # Or use logging module

    conn.commit()
    cursor.close()
    conn.close()
    
    
    
def fetch_existing_preview_data_for_perf_mgmt_monitoring_reporting(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}
    table = "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring"
    key = "performance_management_monitoring"

    cursor.execute(f"""
        SELECT TOP 1 * FROM [AuditPlanningDatabase].[dbo].[{table}]
        WHERE Audit_Plan_Name = ?
        ORDER BY initiate_at DESC
    """, (audit_plan_name,))
    row = cursor.fetchone()

    if row:
        columns = [column[0] for column in cursor.description]
        row_dict = dict(zip(columns, row))

        if "Audit_Plan_date" in row_dict and row_dict["Audit_Plan_date"]:
            row_dict["Audit_Plan_date"] = row_dict["Audit_Plan_date"].strftime("%Y-%m-%d")

        def split(field, count):
            return (str(row_dict.get(field, "") or "").split("||") + [""] * count)[:count]

        # SECTION A (S/N 1–4)
        section_prefix_a = "Audit_Plan_Establish_a_Performance_Management_System"
        for i in range(4):
            index = i + 1
            row_dict[f"computerized_{index}"] = split(f"{section_prefix_a}_Computerised_System", 4)[i]
            row_dict[f"process_{index}"] = split(f"{section_prefix_a}_Document_the_process", 4)[i]
            row_dict[f"walkthrough_{index}"] = split(f"{section_prefix_a}_Document_the_walkthrough_performed", 4)[i]
            row_dict[f"compliance_{index}"] = split(f"{section_prefix_a}_Any_non_compliance", 4)[i]
            row_dict[f"specify_{index}"] = split("Audit_Plan_Establish_a_Performance_Management_specify_if_yes", 4)[i]
            row_dict[f"hyperlink_{index}"] = split("Audit_Plan_Establish_a_Performance_Management_Hyperlink_to_non_compliance_WP", 4)[i]
        row_dict["Establish_a_Performance_Management_System_comment"] = row_dict.get(f"{section_prefix_a}_comments", "")

        # SECTION B (S/N 5–8)
        section_prefix_b = "Audit_Plan_Establish_General"
        for i in range(4):
            index = i + 5
            row_dict[f"computerized_{index}"] = split(f"{section_prefix_b}_Computerised_System", 4)[i]
            row_dict[f"process_{index}"] = split(f"{section_prefix_b}_Document_the_process", 4)[i]
            row_dict[f"walkthrough_{index}"] = split(f"{section_prefix_b}_System_Document_the_walkthrough_performed", 4)[i]
            row_dict[f"compliance_{index}"] = split(f"{section_prefix_b}_Any_non_compliance", 4)[i]
            row_dict[f"specify_{index}"] = split("Audit_Plan_Establish_General_Hspecify_if_yes", 4)[i]
            row_dict[f"hyperlink_{index}"] = split("Audit_Plan_Establish_General_Hyperlink_to_non_compliance_WP", 4)[i]
        row_dict["Establish_General_comment"] = row_dict.get(f"{section_prefix_b}_comments", "")

  
        # SECTION C (S/N 9–15)
        section_prefix_c = "Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans"
        for i in range(7):
            index = i + 9  # This will go from 9 to 15
            row_dict[f"computerized_{index}"] = split(f"{section_prefix_c}_Computerised_System", 7)[i]
            row_dict[f"process_{index}"] = split(f"{section_prefix_c}_Document_the_process", 7)[i]
            row_dict[f"walkthrough_{index}"] = split(f"{section_prefix_c}_System_Document_the_walkthrough_performed", 7)[i]
            row_dict[f"compliance_{index}"] = split(f"{section_prefix_c}_Any_non_compliance", 7)[i]
            row_dict[f"specify_{index}"] = split(f"{section_prefix_c}_Hspecify_if_yes", 7)[i]
            row_dict[f"hyperlink_{index}"] = split(f"{section_prefix_c}_Hyperlink_to_non_compliance_WP", 7)[i]
        row_dict["Establish_Performance_monitoring_and_in_year_revision_of_plans_comment"] = row_dict.get(f"{section_prefix_c}_comments", "")

      
        # SECTION D (S/N 16–19)
        section_prefix_d = "Audit_Plan_Annual_performance_review_and_reporting"
        for i in range(4):
            index = i + 16
            row_dict[f"computerized_{index}"] = split(f"{section_prefix_d}_Computerised_System", 4)[i]
            row_dict[f"process_{index}"] = split(f"{section_prefix_d}_Document_the_process", 4)[i]
            row_dict[f"walkthrough_{index}"] = split(f"{section_prefix_d}_System_Document_the_walkthrough_performed", 4)[i]
            row_dict[f"compliance_{index}"] = split(f"{section_prefix_d}_Any_non_compliance", 4)[i]
            row_dict[f"specify_{index}"] = split(f"{section_prefix_d}_specify_if_yes", 4)[i]
            row_dict[f"hyperlink_{index}"] = split(f"{section_prefix_d}_Hyperlink_to_non_compliance_WP", 4)[i]
        row_dict["Annual_performance_review_and_reporting_comment"] = row_dict.get(f"{section_prefix_d}_comments", "")


        result[key] = row_dict

    cursor.close()
    conn.close()
    return result










# A). Process Flow: Establish a Performance Management System
def insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 5)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 5)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 5)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 5)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 5)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(1, 5)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("walkthrough_inventory", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
                SET 
                    Audit_Plan_Establish_a_Performance_Management_System_Computerised_System = ?,
                    Audit_Plan_Establish_a_Performance_Management_System_Document_the_process = ?,
                    Audit_Plan_Establish_a_Performance_Management_System_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Establish_a_Performance_Management_System_Any_non_compliance = ?,
                    Audit_Plan_Establish_a_Performance_Management_specify_if_yes = ?,
                    Audit_Plan_Establish_a_Performance_Management_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Establish_a_Performance_Management_System_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                hyperlink_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Perf mgmt monitoring reporting - MFMA - Establish a Performance Management System successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# B). Process Flow: General  
def insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_general(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(5, 9)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(5, 9)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(5, 9)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(5, 9)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(5, 9)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(5, 9)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("walkthrough_inventory", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
                SET 
                    Audit_Plan_Establish_General_Computerised_System = ?,
                    Audit_Plan_Establish_General_Document_the_process = ?,
                    Audit_Plan_Establish_General_System_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Establish_General_Any_non_compliance = ?,
                    Audit_Plan_Establish_General_Hspecify_if_yes = ?,
                    Audit_Plan_Establish_General_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Establish_General_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                hyperlink_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Perf mgmt monitoring reporting - MFMA - General successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Performance monitoring and in-year revision of plans
def insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_performance_monitoring_and_in_year_revision(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(9, 16)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(9, 16)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(9, 16)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(9, 16)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(9, 16)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(9, 16)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("walkthrough_inventory", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
                SET 
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Computerised_System = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Document_the_process = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_System_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Any_non_compliance = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hspecify_if_yes = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                hyperlink_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Perf mgmt monitoring reporting - MFMA - Performance monitoring and in-year revision of plans successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Annual performance review and reporting
def insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_annual_performance_review_and_reporting(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(16, 20)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(16, 20)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(16, 20)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(16, 20)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(16, 20)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(16, 20)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("walkthrough_inventory", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring]
                SET 
                    Audit_Plan_Annual_performance_review_and_reporting_Computerised_System = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_Document_the_process = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_System_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_Any_non_compliance = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_specify_if_yes = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Annual_performance_review_and_reporting_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                hyperlink_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Perf mgmt monitoring reporting - MFMA - Annual performance review and reporting successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    


    
































  
def update_all_Perf_mgmt_monitoring_reporting_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table = "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring"
    columns = [
        # Section A
        'Audit_Plan_Establish_a_Performance_Management_System_Computerised_System',
        'Audit_Plan_Establish_a_Performance_Management_System_Document_the_process',
        'Audit_Plan_Establish_a_Performance_Management_System_Document_the_walkthrough_performed',
        'Audit_Plan_Establish_a_Performance_Management_System_Any_non_compliance',
        'Audit_Plan_Establish_a_Performance_Management_specify_if_yes',
        'Audit_Plan_Establish_a_Performance_Management_Hyperlink_to_non_compliance_WP',
        'Audit_Plan_Establish_a_Performance_Management_System_comments',

        # Section B
        'Audit_Plan_Establish_General_Computerised_System',
        'Audit_Plan_Establish_General_Document_the_process',
        'Audit_Plan_Establish_General_System_Document_the_walkthrough_performed',
        'Audit_Plan_Establish_General_Any_non_compliance',
        'Audit_Plan_Establish_General_Hspecify_if_yes',
        'Audit_Plan_Establish_General_Hyperlink_to_non_compliance_WP',
        'Audit_Plan_Establish_General_comments',

        # Section C
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Computerised_System',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Document_the_process',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_System_Document_the_walkthrough_performed',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Any_non_compliance',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hspecify_if_yes',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hyperlink_to_non_compliance_WP',
        'Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_comments',

        # Section D
        'Audit_Plan_Annual_performance_review_and_reporting_Computerised_System',
        'Audit_Plan_Annual_performance_review_and_reporting_Document_the_process',
        'Audit_Plan_Annual_performance_review_and_reporting_System_Document_the_walkthrough_performed',
        'Audit_Plan_Annual_performance_review_and_reporting_Any_non_compliance',
        'Audit_Plan_Annual_performance_review_and_reporting_specify_if_yes',
        'Audit_Plan_Annual_performance_review_and_reporting_Hyperlink_to_non_compliance_WP',
        'Audit_Plan_Annual_performance_review_and_reporting_comments'
    ]

    columns_clause = ', '.join(columns)
    cursor.execute(f"""
        SELECT {columns_clause}
        FROM [AuditPlanningDatabase].[dbo].[{table}]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    row = cursor.fetchone()

    if row and all(value is not None and str(value).strip() != '' for value in row):
        cursor.execute(f"""
            UPDATE [AuditPlanningDatabase].[dbo].[{table}]
            SET Audit_Plan_Sub_Category_Status = 'Performed'
            WHERE Audit_Plan_Name = ?
        """, (audit_plan_name,))
        flash("All sections under Performance Management Monitoring completed. Status updated to 'Performed'.", "success")
    else:
        flash("Some required fields are still missing. Please complete all sections before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()
