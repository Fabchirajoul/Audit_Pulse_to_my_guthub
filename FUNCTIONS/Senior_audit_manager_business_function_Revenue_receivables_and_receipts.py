from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection

def insert_auditee_into_all_Revenue_receivables_and_receipts_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Revenue receivables and receipts"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange",
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange",
         "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables",
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts"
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
    
    
def fetch_all_Revenue_receivables_and_receipts_info(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {

        
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange" : "RR_Revenue_non_exchange",
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange" : "RR_Revenue_exchange",
         "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables" : "RR_receipts_Receivables",
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts" : "RR_receipts_Receipts"
    }

    for table, key in table_map.items():
        cursor.execute(f"""
            SELECT TOP 1 * FROM [AuditPlanningDatabase].[dbo].[{table}]
            WHERE Audit_Plan_Name = ?
            ORDER BY initiate_at DESC
        """, (audit_plan_name,))
        row = cursor.fetchone()

        if row:
            columns = [column[0] for column in cursor.description]
            row_dict = dict(zip(columns, row))

            # ✅ Format date field as 'YYYY-MM-DD' for HTML input if it exists
            if "Audit_Plan_date" in row_dict and row_dict["Audit_Plan_date"]:
                row_dict["Audit_Plan_date"] = row_dict["Audit_Plan_date"].strftime("%Y-%m-%d")

            result[key] = row_dict

    cursor.close()
    conn.close()
    return result



    
    
# 1. Revenue Non Exchange

# A). Process Flow: Appropriated funds / Equitable share/ Unconditional allocations Comment
def insert_Revenue_receivables_and_receipts_Appropriated_funds(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 2)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 2)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 2)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 2)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 2)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(1, 2)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
                SET 
                    Audit_Plan_Appropriated_funds_Computerised_System = ?,
                    Audit_Plan_Appropriated_funds_Document_the_process = ?,
                    Audit_Plan_Appropriated_funds_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Appropriated_funds_Any_non_compliance = ?,
                    Audit_Plan_Appropriated_funds_specify_if_yes_if_yes = ?,
                    Audit_Plan_Appropriated_funds_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_RAppropriated_funds_comments = ?,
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

            flash("Revenue receivables and receipts - Appropriated funds / Equitable share/ Unconditional allocations Comment successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# B). Process Flow: Conditional grants / allocations / Statutory funds
def insert_Revenue_receivables_and_receipts_conditional_grants_allocations_statutory_funds(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(2, 3)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(2, 3)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(2, 3)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(2, 3)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(2, 3)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(2, 3)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
                SET 
                    Audit_Plan_Conditional_grants_Computerised_System = ?,
                    Audit_Plan_Conditional_grants_Document_the_process = ?,
                    Audit_Plan_Conditional_grants_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Conditional_grants_Any_non_compliance = ?,
                    Audit_Plan_Conditional_grants_specify_if_yes_if_yes = ?,
                    Audit_Plan_Conditional_grants_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Conditional_grants_comments = ?,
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

            flash("Revenue receivables and receipts - Conditional grants / allocations / Statutory funds successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# C). Process Flow: Own non-exchange revenue
def insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(3, 4)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(3, 4)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(3, 4)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(3, 4)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(3, 4)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(3, 4)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
                SET 
                    Audit_Plan_Own_non_exchange_revenue_Computerised_System = ?,
                    Audit_Plan_Own_non_exchange_revenue_Document_the_process = ?,
                    Audit_Plan_Own_non_exchange_revenue_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Own_non_exchange_revenue_Any_non_compliance = ?,
                    Audit_Plan_Own_non_exchange_revenue_specify_if_yes_if_yes = ?,
                    Audit_Plan_Own_non_exchange_revenue_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Own_non_exchange_revenue_comments = ?,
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

            flash("Revenue receivables and receipts - Own non-exchange revenue successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# D). Process Flow: Other non-exchange income (e.g. interest, dividends, etc.)
def insert_Revenue_receivables_and_receipts_other_non_exchange_income(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 5)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 5)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 5)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 5)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 5)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(4, 5)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange]
                SET 
                    Audit_Plan_Other_non_exchange_income_Computerised_System = ?,
                    Audit_Plan_Other_non_exchange_income_Document_the_process = ?,
                    Audit_Plan_Other_non_exchange_income_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Other_non_exchange_income_Any_non_compliance = ?,
                    Audit_Plan_Other_non_exchange_income_specify_if_yes_if_yes = ?,
                    Audit_Plan_Other_non_exchange_income_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Other_non_exchange_income_comments = ?,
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

            flash("Revenue receivables and receipts - Other non-exchange income (e.g. interest, dividends, etc.) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# 2. Revenue Exchange

# A). Process Flow: Revenue management system
def insert_Revenue_exchange_Revenue_receivables_and_receipts_revenue_management_system(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 7)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 7)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 7)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 7)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 7)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(1, 7)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Revenue_management_system_Computerised_System = ?,
                    Audit_Plan_Revenue_management_system_Document_the_process = ?,
                    Audit_Plan_Revenue_management_system_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Revenue_management_system_Any_non_compliance = ?,
                    Audit_Plan_Revenue_management_system_specify_if_yes_if_yes = ?,
                    Audit_Plan_Revenue_management_system_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Revenue_management_system_comments = ?,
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

            flash("Revenue receivables and receipts - Revenue management system successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# B). Process Flow: Receiving orders / requests for delivery of services
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_request_for_delievry_of_services(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(7, 8)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(7, 8)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(7, 8)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(7, 8)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(7, 8)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(7, 8)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Receiving_orders_Computerised_System = ?,
                    Audit_Plan_Receiving_orders_Document_the_process = ?,
                    Audit_Plan_Receiving_orders_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Receiving_orders_Any_non_compliance = ?,
                    Audit_Plan_Receiving_orders_specify_if_yes_if_yes = ?,
                    Audit_Plan_Receiving_orders_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Receiving_orders_comments = ?,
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

            flash("Revenue receivables and receipts - Receiving orders / requests for delivery of services successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# C). Process Flow: Delivering services
def insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_services(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(8, 9)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(8, 9)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(8, 9)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(8, 9)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(8, 9)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(8, 9)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Delivering_services_Computerised_System = ?,
                    Audit_Plan_Delivering_services_Document_the_process = ?,
                    Audit_Plan_Delivering_services_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Delivering_services_Any_non_compliance = ?,
                    Audit_Plan_Delivering_services_specify_if_yes_if_yes = ?,
                    Audit_Plan_Delivering_services_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Delivering_services_comments = ?,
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

            flash("Revenue receivables and receipts - Delivering services successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Invoicing
def insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(9, 10)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(9, 10)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(9, 10)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(9, 10)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(9, 10)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(9, 10)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Invoicing_Computerised_System = ?,
                    Audit_Plan_Invoicing_Document_the_process = ?,
                    Audit_Plan_Invoicing_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Invoicing_Any_non_compliance= ?,
                    Audit_Plan_Invoicing_specify_if_yes_if_yes = ?,
                    Audit_Plan_Invoicing_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Invoicing_comments = ?,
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

            flash("Revenue receivables and receipts - Invoicing successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# E). Process Flow: Property rates: Municipalities andd municipal entities (only)
def insert_Revenue_exchange_Revenue_receivables_and_receipts_property_rates_municipalities_and_municipal_entities_only(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(10, 12)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(10, 12)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(10, 12)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(10, 12)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(10, 12)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(10, 12)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Municipalities_and_municipal_entities_Computerised_System = ?,
                    Audit_Plan_Municipalities_and_municipal_entities_Document_the_process = ?,
                    Audit_Plan_Municipalities_and_municipal_entities_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Municipalities_and_municipal_entities_Any_non_compliance= ?,
                    Audit_Plan_Municipalities_and_municipal_entities_specify_if_yes_if_yes = ?,
                    Audit_Plan_Municipalities_and_municipal_entities_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Municipalities_and_municipal_entities_comments = ?,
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

            flash("Revenue receivables and receipts - Property rates: Municipalities andd municipal entities (only) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# F). Process Flow: Frequency of invoicing
def insert_Revenue_exchange_Revenue_receivables_and_receipts_frequency_of_invoicing(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(12, 13)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(12, 13)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(12, 13)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(12, 13)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(12, 13)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(12, 13)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Frequency_of_invoicing_Computerised_System = ?,
                    Audit_Plan_Frequency_of_invoicing_Document_the_process = ?,
                    Audit_Plan_Frequency_of_invoicing_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Frequency_of_invoicing_Any_non_compliance= ?,
                    Audit_Plan_Frequency_of_invoicing_specify_if_yes_if_yes = ?,
                    Audit_Plan_Frequency_of_invoicing_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Frequency_of_invoicing_comments = ?,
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

            flash("Revenue receivables and receipts - Frequency of invoicing successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# G). Process Flow: Receiving orders / approval to sell goods
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_and_approval_to_sell_goods(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(13, 15)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(13, 15)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(13, 15)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(13, 15)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(13, 15)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(13, 15)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_Computerised_System = ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_Document_the_process = ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_Any_non_compliance= ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_specify_if_yes_if_yes = ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Receiving_orders_approval_to_sell_goods_comments = ?,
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

            flash("Revenue receivables and receipts - Receiving orders / approval to sell goodssuccessfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# H). Process Flow: Delivering goods
def insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_goods_revenue_exchange(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(15, 16)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(15, 16)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(15, 16)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(15, 16)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(15, 16)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(15, 16)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_Delivering_goods_Computerised_System = ?,
                    Audit_Plan_Delivering_goods_Document_the_process = ?,
                    Audit_Plan_Delivering_goods_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Delivering_goods_Any_non_compliance= ?,
                    Audit_Plan_Delivering_goods_specify_if_yes_if_yes = ?,
                    Audit_Plan_Delivering_goods_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Delivering_goods_comments = ?,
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

            flash("Revenue receivables and receipts - Delivering goods goodssuccessfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# I). Process Flow: Invoicing
def insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing_again_revenue_exchange(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(16, 18)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(16, 18)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(16, 18)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(16, 18)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(16, 18)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(16, 18)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange]
                SET 
                    Audit_Plan_I_Invoicing_Computerised_System = ?,
                    Audit_Plan_I_Invoicing_Document_the_process = ?,
                    Audit_Plan_I_Invoicing_Document_the_walkthrough_performed = ?,
                    Audit_Plan_I_Invoicing_Any_non_compliance= ?,
                    Audit_Plan_I_Invoicing_specify_if_yes_if_yes = ?,
                    Audit_Plan_I_Invoicing_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_I_Invoicing_comments = ?,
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

            flash("Revenue receivables and receipts - Invoicing goods successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# 3. Receivables

# A). Process Flow: Revenue management system
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_revenue_management_systems(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 3)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 3)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 3)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 3)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 3)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(1, 3)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
                SET 
                    Audit_Plan_Revenue_management_system_Computerised_System = ?,
                    Audit_Plan_Revenue_management_system_Document_the_process = ?,
                    Audit_Plan_Revenue_management_system_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Revenue_management_system_Any_non_compliance = ?,
                    Audit_Plan_Revenue_management_system_specify_if_yes_if_yes = ?,
                    Audit_Plan_Revenue_management_system_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Revenue_management_system_comments = ?,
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

            flash("Revenue receivables and receipts - Revenue management system successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# B). Process Flow: Receivables master data control
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_receibale_master_data_control(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(3, 4)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(3, 4)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(3, 4)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(3, 4)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(3, 4)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(3, 4)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
                SET 
                    Audit_Plan_Receivables_master_data_control_Computerised_System = ?,
                    Audit_Plan_Receivables_master_data_control_Document_the_process = ?,
                    Audit_Plan_Receivables_master_data_control_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Receivables_master_data_control_Any_non_compliance = ?,
                    Audit_Plan_Receivables_master_data_control_system_specify_if_yes_if_yes = ?,
                    Audit_Plan_Receivables_master_data_control_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Receivables_master_data_control_comments = ?,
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

            flash("Revenue receivables and receipts - Receivables master data control successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Recording of receivable
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_recording_of_receivaibles(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 5)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 5)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 5)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 5)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 5)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(4, 5)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
                SET 
                    Audit_Plan_Recording_of_receivable_Computerised_System = ?,
                    Audit_Plan_Recording_of_receivable_Document_the_process = ?,
                    Audit_Plan_Recording_of_receivable_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_of_receivable_Any_non_compliance = ?,
                    Audit_Plan_Recording_of_receivable_specify_if_yes_if_yes = ?,
                    Audit_Plan_Recording_of_receivable_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_of_receivable_comments = ?,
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

            flash("Revenue receivables and receipts - Recording of receivable successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Managing receivables
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_managing_receibles_last_one(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(5, 10)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(5, 10)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(5, 10)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(5, 10)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(5, 10)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(5, 10)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables]
                SET 
                    Audit_Plan_Managing_receivables_Computerised_System = ?,
                    Audit_Plan_Managing_receivables_Document_the_process = ?,
                    Audit_Plan_Managing_receivables_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Managing_receivables_Any_non_compliance = ?,
                    Audit_Plan_Managing_receivables_specify_if_yes_if_yes = ?,
                    Audit_Plan_Managing_receivables_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Managing_receivables_comments = ?,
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

            flash("Revenue receivables and receipts - Recording of receivable successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# 4. Receipts

# A). Process Flow: Cash receipts
def insert_Revenue_exchange_Revenue_receivables_and_receipts_receipts_cash_receipts(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 3)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 3)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 3)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 3)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 3)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(1, 3)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
                SET 
                    Audit_Plan_Cash_receipts_Computerised_System = ?,
                    Audit_Plan_Cash_receipts_Document_the_process = ?,
                    Audit_Plan_Cash_receipts_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Cash_receipts_Any_non_compliance = ?,
                    Audit_Plan_Cash_receipts_specify_if_yes_if_yes= ?,
                    Audit_Plan_Cash_receipts_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Cash_receipts_comments = ?,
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

            flash("Revenue receivables and receipts - Cash receipts successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# B). Process Flow: Electronic payments received
def insert_Revenue_exchange_Revenue_receivables_and_receipts_electronic_paymemts_received(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(3, 4)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(3, 4)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(3, 4)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(3, 4)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(3, 4)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(3, 4)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
                SET 
                    Audit_Plan_Electronic_payments_received_Computerised_System = ?,
                    Audit_Plan_Electronic_payments_received_Document_the_process = ?,
                    Audit_Plan_Electronic_payments_received_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Electronic_payments_received_Any_non_compliance = ?,
                    Audit_Plan_Electronic_payments_received_specify_if_yes_if_yes= ?,
                    Audit_Plan_Electronic_payments_received_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Electronic_payments_received_comments = ?,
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

            flash("Revenue receivables and receipts - Electronic payments received successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Recording of receipts
def insert_Revenue_exchange_Revenue_receivables_and_receipts_recording_of_receipts_last_category(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 5)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 5)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 5)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 5)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 5)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(4, 5)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            hyperlink_non_compliance = "||".join(hyperlink_values)
            comment = data.get("idp_comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts]
                SET 
                    Audit_Plan_Recording_of_receipts_Computerised_System = ?,
                    Audit_Plan_Recording_of_receipts_Document_the_process = ?,
                    Audit_Plan_Recording_of_receipts_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_of_receipts_Any_non_compliance = ?,
                    Audit_Plan_Recording_of_receipts_Document_specify_if_yes_if_yes= ?,
                    Audit_Plan_Recording_of_receipts_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_of_receipts_comments = ?,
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

            flash("Revenue receivables and receipts - Recording of receipts successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
def update_all_revenue_receivables_last_category_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange": [
            'Audit_Plan_Appropriated_funds_Computerised_System',
            'Audit_Plan_Appropriated_funds_Document_the_process',
            'Audit_Plan_Appropriated_funds_Document_the_walkthrough_performed',
            'Audit_Plan_Appropriated_funds_Any_non_compliance',
            'Audit_Plan_Appropriated_funds_specify_if_yes_if_yes',
            'Audit_Plan_Appropriated_funds_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_RAppropriated_funds_comments',
            'Audit_Plan_Conditional_grants_Computerised_System',
            'Audit_Plan_Conditional_grants_Document_the_process',
            'Audit_Plan_Conditional_grants_Document_the_walkthrough_performed',
            'Audit_Plan_Conditional_grants_Any_non_compliance',
            'Audit_Plan_Conditional_grants_specify_if_yes_if_yes',
            'Audit_Plan_Conditional_grants_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Conditional_grants_comments',
            'Audit_Plan_Own_non_exchange_revenue_Computerised_System',
            'Audit_Plan_Own_non_exchange_revenue_Document_the_process',
            'Audit_Plan_Own_non_exchange_revenue_Document_the_walkthrough_performed',
            'Audit_Plan_Own_non_exchange_revenue_Any_non_compliance',
            'Audit_Plan_Own_non_exchange_revenue_specify_if_yes_if_yes',
            'Audit_Plan_Own_non_exchange_revenue_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Own_non_exchange_revenue_comments',
            'Audit_Plan_Other_non_exchange_income_Computerised_System',
            'Audit_Plan_Other_non_exchange_income_Document_the_process',
            'Audit_Plan_Other_non_exchange_income_Document_the_walkthrough_performed',
            'Audit_Plan_Other_non_exchange_income_Any_non_compliance',
            'Audit_Plan_Other_non_exchange_income_specify_if_yes_if_yes',
            'Audit_Plan_Other_non_exchange_income_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Other_non_exchange_income_comments'
        ],
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange": [
            'Audit_Plan_Revenue_management_system_Computerised_System',
            'Audit_Plan_Revenue_management_system_Document_the_process',
            'Audit_Plan_Revenue_management_system_Document_the_walkthrough_performed',
            'Audit_Plan_Revenue_management_system_Any_non_compliance',
            'Audit_Plan_Revenue_management_system_specify_if_yes_if_yes',
            'Audit_Plan_Revenue_management_system_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Revenue_management_system_comments',
            'Audit_Plan_Receiving_orders_Computerised_System',
            'Audit_Plan_Receiving_orders_Document_the_process',
            'Audit_Plan_Receiving_orders_Document_the_walkthrough_performed',
            'Audit_Plan_Receiving_orders_Any_non_compliance',
            'Audit_Plan_Receiving_orders_specify_if_yes_if_yes',
            'Audit_Plan_Receiving_orders_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Receiving_orders_comments',
            'Audit_Plan_Delivering_services_Computerised_System',
            'Audit_Plan_Delivering_services_Document_the_process',
            'Audit_Plan_Delivering_services_Document_the_walkthrough_performed',
            'Audit_Plan_Delivering_services_Any_non_compliance',
            'Audit_Plan_Delivering_services_specify_if_yes_if_yes',
            'Audit_Plan_Delivering_services_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Delivering_services_comments',
            'Audit_Plan_Invoicing_Computerised_System',
            'Audit_Plan_Invoicing_Document_the_process',
            'Audit_Plan_Invoicing_Document_the_walkthrough_performed',
            'Audit_Plan_Invoicing_Any_non_compliance',
            'Audit_Plan_Invoicing_specify_if_yes_if_yes',
            'Audit_Plan_Invoicing_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Invoicing_comments'
        ],
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables": [
            'Audit_Plan_Revenue_management_system_Computerised_System',
            'Audit_Plan_Revenue_management_system_Document_the_process',
            'Audit_Plan_Revenue_management_system_Document_the_walkthrough_performed',
            'Audit_Plan_Revenue_management_system_Any_non_compliance',
            'Audit_Plan_Revenue_management_system_specify_if_yes_if_yes',
            'Audit_Plan_Revenue_management_system_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Revenue_management_system_comments',
            'Audit_Plan_Receivables_master_data_control_Computerised_System',
            'Audit_Plan_Receivables_master_data_control_Document_the_process',
            'Audit_Plan_Receivables_master_data_control_Document_the_walkthrough_performed',
            'Audit_Plan_Receivables_master_data_control_Any_non_compliance',
            'Audit_Plan_Receivables_master_data_control_system_specify_if_yes_if_yes',
            'Audit_Plan_Receivables_master_data_control_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Receivables_master_data_control_comments',
            'Audit_Plan_Recording_of_receivable_Computerised_System',
            'Audit_Plan_Recording_of_receivable_Document_the_process',
            'Audit_Plan_Recording_of_receivable_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_of_receivable_Any_non_compliance',
            'Audit_Plan_Recording_of_receivable_specify_if_yes_if_yes',
            'Audit_Plan_Recording_of_receivable_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Recording_of_receivable_comments',
            'Audit_Plan_Managing_receivables_Computerised_System',
            'Audit_Plan_Managing_receivables_Document_the_process',
            'Audit_Plan_Managing_receivables_Document_the_walkthrough_performed',
            'Audit_Plan_Managing_receivables_Any_non_compliance',
            'Audit_Plan_Managing_receivables_specify_if_yes_if_yes',
            'Audit_Plan_Managing_receivables_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Managing_receivables_comments'
        ],
        "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts": [
            'Audit_Plan_Cash_receipts_Computerised_System',
            'Audit_Plan_Cash_receipts_Document_the_process',
            'Audit_Plan_Cash_receipts_Document_the_walkthrough_performed',
            'Audit_Plan_Cash_receipts_Any_non_compliance',
            'Audit_Plan_Cash_receipts_specify_if_yes_if_yes',
            'Audit_Plan_Cash_receipts_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Cash_receipts_comments',
            'Audit_Plan_Electronic_payments_received_Computerised_System',
            'Audit_Plan_Electronic_payments_received_Document_the_process',
            'Audit_Plan_Electronic_payments_received_Document_the_walkthrough_performed',
            'Audit_Plan_Electronic_payments_received_Any_non_compliance',
            'Audit_Plan_Electronic_payments_received_specify_if_yes_if_yes',
            'Audit_Plan_Electronic_payments_received_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Electronic_payments_received_comments',
            'Audit_Plan_Recording_of_receipts_Computerised_System',
            'Audit_Plan_Recording_of_receipts_Document_the_process',
            'Audit_Plan_Recording_of_receipts_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_of_receipts_Any_non_compliance',
            'Audit_Plan_Recording_of_receipts_Document_specify_if_yes_if_yes',
            'Audit_Plan_Recording_of_receipts_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Recording_of_receipts_comments'
        ]
    }

    all_passed = True
    incomplete_table = None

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
            incomplete_table = table
            break

    if all_passed:
        for table in table_checks:
            cursor.execute(f"""
                UPDATE [AuditPlanningDatabase].[dbo].[{table}]
                SET Audit_Plan_Sub_Category_Status = 'Performed'
                WHERE Audit_Plan_Name = ?
            """, (audit_plan_name,))
        flash("All sections under Revenue receivables and receipts completed. Status updated to 'Performed'.", "success")
    else:
        table_label = incomplete_table.split("_")[-1].replace('_', ' ')
        flash(f"Incomplete fields found in: '{table_label}'. Please complete all required inputs before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()





