from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection



def insert_auditee_into_mfma_business_process_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "MFMA Consequence management"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management"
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
    
    
    
def fetch_existing_auditee_info_mfma_consequences_management(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}
    table = "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management"
    key = "consequence_management"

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

        # Helper to split and pad
        def split_or_blank(field, expected_length):
            return str(row_dict.get(field, "")).split("||") + [""] * expected_length

        # Define the relevant process-related fields
        process_fields = [
            "Audit_Plan_Compliance_management_system_Document_the_process",
            "Audit_Plan_Structures_for_consequence_management_Document_the_process",
            "Audit_Plan_Reporting_of_Allegations_Document_the_process",
            "Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_process",
            "Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_process",
            "Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_process",
            "Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_process",
            "Audit_Plan_Prior_year_audit_findings_Document_the_process",
        ]

        walkthrough_fields = [f.replace("Document_the_process", "Document_the_walkthrough_performed") for f in process_fields]
        compliance_fields = [f.replace("Document_the_process", "Any_non_compliance") for f in process_fields]
        specify_fields = [f.replace("Document_the_process", "specify_if_yes") for f in process_fields]

        # Matching row counts for each block (1–6, 7–13, ..., 41)
        ranges = [6, 7, 2, 7, 8, 7, 3, 1]  # Total 41

        process_list = []
        walkthrough_list = []
        compliance_list = []
        specify_list = []

        for idx, count in enumerate(ranges):
            process_list += split_or_blank(process_fields[idx], count)[:count]
            walkthrough_list += split_or_blank(walkthrough_fields[idx], count)[:count]
            compliance_list += split_or_blank(compliance_fields[idx], count)[:count]
            specify_list += split_or_blank(specify_fields[idx], count)[:count]

        row_dict["process_list"] = process_list
        row_dict["walkthrough_list"] = walkthrough_list
        row_dict["compliance_list"] = compliance_list
        row_dict["specify_list"] = specify_list

        # Comments (keep exact SQL column names)
        comment_fields = [
            "Audit_Plan_Compliance_management_system_comments",
            "Audit_Plan_Structures_for_consequence_management_comments",
            "Audit_Plan_Reporting_of_Allegations_comments",
            "Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_comments",
            "Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_comments",
            "Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_comments",
            "Audit_Plan_Investigation_of_allegations_of_financial_misconduct_comments",
            "Audit_Plan_Prior_year_audit_findings_comments",
        ]

        for field in comment_fields:
            row_dict[field] = row_dict.get(field, "")

        result[key] = row_dict

    cursor.close()
    conn.close()
    return result





# A). Process Flow: Compliance management system
def insert_mfma_consequence_management_compliance_management_system(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 7)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 7)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 7)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 7)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Compliance_management_system_Document_the_process = ?,
                    Audit_Plan_Compliance_management_system_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Compliance_management_system_Any_non_compliance = ?,
                    Audit_Plan_Compliance_management_specify_if_yes = ?,
                    Audit_Plan_Compliance_management_system_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Compliance management system successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

    
    

# B). Process Flow: Structures for consequence management
def insert_mfma_consequence_management_compliance_structure_for_consequence_management(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(7, 14)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(7, 14)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(7, 14)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(7, 14)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_structure", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Structures_for_consequence_management_Document_the_process = ?,
                    Audit_Plan_Structures_for_consequence_management_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Structures_for_consequence_management_Any_non_compliance = ?,
                    Audit_Plan_Structures_for_consequence_management_specify_if_yes = ?,
                    Audit_Plan_Structures_for_consequence_management_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Structures for consequence management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Reporting of Allegations
def insert_mfma_consequence_management_compliance_reporting_of_allegations(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(14, 16)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(14, 16)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(14, 16)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(14, 16)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_structure", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Reporting_of_Allegations_Document_the_process = ?,
                    Audit_Plan_Reporting_of_Allegations_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Reporting_of_Allegations_Any_non_compliance = ?,
                    Audit_Plan_Reporting_of_Allegations_specify_if_yes = ?,
                    Audit_Plan_Reporting_of_Allegations_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Reporting of Allegations successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Process for dealing with Unauthorised Expenditure
def insert_mfma_consequence_management_compliance_process_of_dealing_with_unathorized_expenditures(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(16, 23)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(16, 23)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(16, 23)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(16, 23)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_process = ?,
                    Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Any_non_compliance = ?,
                    Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_specify_if_yes = ?,
                    Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Process for dealing with Unauthorised Expenditure successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# E). Process Flow: Process for dealing with Irregular Expenditure
def insert_mfma_consequence_management_compliance_process_for_dealing_with_irregular_expenditure(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(23, 31)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(23, 31)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(23, 31)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(23, 31)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_process = ?,
                    Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Any_non_compliance = ?,
                    Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_specify_if_yes = ?,
                    Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Process for dealing with Irregular Expenditure successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# F). Process Flow: Process for dealing with Fruitless and Wasteful Expenditure
def insert_mfma_consequence_management_compliance_process_for_dealing_with_fruitless_and_wasteful_expenditures(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(31, 38)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(31, 38)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(31, 38)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(31, 38)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_process = ?,
                    Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Any_non_compliance= ?,
                    Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_specify_if_yes = ?,
                    Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Process for dealing with Fruitless and Wasteful Expenditure successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# G). Process Flow: Investigation of allegations of financial misconduct, fraud and other improper conduct
def insert_mfma_consequence_management_compliance_investigation_of_allegations_of_financial_misconduct_fraud_and_other_improper_conduct(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(38, 41)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(38, 41)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(38, 41)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(38, 41)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_process = ?,
                    Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Any_non_compliance = ?,
                    Audit_Plan_Investigation_of_allegations_of_financial_misconduct_specify_if_yes = ?,
                    Audit_Plan_Investigation_of_allegations_of_financial_misconduct_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Investigation of allegations of financial misconduct, fraud and other improper conduct successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# H). Process Flow: Prior year audit findings
def insert_mfma_consequence_management_compliance_prior_year_end_findings(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect and join values from 6 rows using ||
            document_process_values = [data.get(f"process_{i}", "") for i in range(41, 42)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(41, 42)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(41, 42)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(41, 42)]  # Update field names here

            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            comment = data.get("walkthrough_inventory", "")

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management]
                SET 
                    Audit_Plan_Prior_year_audit_findings_Document_the_process = ?,
                    Audit_Plan_Prior_year_audit_findings_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Prior_year_audit_findings_Any_non_compliance = ?,
                    Audit_Plan_Prior_year_audit_findings_specify_if_yes = ?,
                    Audit_Plan_Prior_year_audit_findings_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))
            flash("MFMA Consequence management - Prior year audit findings successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
def update_all_mfma_consequences_table_results_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {


        "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management": [
            'Audit_Plan_Compliance_management_system_Document_the_process',
            'Audit_Plan_Compliance_management_system_Document_the_walkthrough_performed',
            'Audit_Plan_Compliance_management_system_Any_non_compliance',
            'Audit_Plan_Compliance_management_specify_if_yes',  # ← FIXED LINE
            'Audit_Plan_Compliance_management_system_comments',
            'Audit_Plan_Structures_for_consequence_management_Document_the_process',
            'Audit_Plan_Structures_for_consequence_management_Document_the_walkthrough_performed',
            'Audit_Plan_Structures_for_consequence_management_Any_non_compliance',
            'Audit_Plan_Structures_for_consequence_management_specify_if_yes',
            'Audit_Plan_Structures_for_consequence_management_comments',
            'Audit_Plan_Reporting_of_Allegations_Document_the_process',
            'Audit_Plan_Reporting_of_Allegations_Document_the_walkthrough_performed',
            'Audit_Plan_Reporting_of_Allegations_Any_non_compliance',
            'Audit_Plan_Reporting_of_Allegations_specify_if_yes',
            'Audit_Plan_Reporting_of_Allegations_comments',
            'Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_process',
            'Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_walkthrough_performed',
            'Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Any_non_compliance',
            'Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_specify_if_yes',
            'Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_comments',
            'Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_process',
            'Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_walkthrough_performed',
            'Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Any_non_compliance',
            'Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_specify_if_yes',
            'Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_comments',
            'Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_process',
            'Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_walkthrough_performed',
            'Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Any_non_compliance',
            'Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_specify_if_yes',
            'Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_comments',
            'Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_process',
            'Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_walkthrough_performed',
            'Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Any_non_compliance',
            'Audit_Plan_Investigation_of_allegations_of_financial_misconduct_specify_if_yes',
            'Audit_Plan_Investigation_of_allegations_of_financial_misconduct_comments',
            'Audit_Plan_Prior_year_audit_findings_Document_the_process',
            'Audit_Plan_Prior_year_audit_findings_Document_the_walkthrough_performed',
            'Audit_Plan_Prior_year_audit_findings_Any_non_compliance',
            'Audit_Plan_Prior_year_audit_findings_specify_if_yes',
            'Audit_Plan_Prior_year_audit_findings_comments'
        ]

    }

    all_passed = True

    for table, columns in table_checks.items():
        columns_clause = ', '.join(columns)
        cursor.execute(f"""
            SELECT {columns_clause}
            FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE Audit_Plan_Name = ?
        """, (audit_plan_name,))
        row = cursor.fetchone()

        if not row or not all(value is not None and str(value).strip() != '' for value in row):
            all_passed = False
            break

    if all_passed:
        for table in table_checks:
            cursor.execute(f"""
                UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                SET Audit_Plan_Sub_Category_Status = 'Performed'
                WHERE Audit_Plan_Name = ?
            """, (audit_plan_name,))
        flash("All sections under MFMA Consequence management completed. Status updated to 'Performed'.", "success")
    else:
        flash("Some required fields are still missing. Please complete all sections before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()