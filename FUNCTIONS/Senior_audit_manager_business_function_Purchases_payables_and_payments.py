from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection

def insert_auditee_into_all_purchases_and_payables_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Purchases payables and payments"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services",
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment"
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
    
    
def fetch_all_purchases_and_payables_info(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services": "purchases_services",
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment": "payable_and_payment"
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



# Purchase Services

# A). Process Flow: Nature of services (Income tax considerations (if applicable)
def insert_purchase_payable_services_nature_of_services_income_tax_considerations(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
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
            comment = data.get("comment", "")

            # Update query
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
                SET 
                    Audit_Plan_Nature_of_services_Computerised_System = ?,
                    Audit_Plan_Nature_of_services_Document_the_process = ?,
                    Audit_Plan_Nature_of_services_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Nature_of_services_Any_non_compliance = ?,
                    Audit_Plan_Nature_of_services_specify_if_yes_if_yes = ?,
                    Audit_Plan_Nature_of_services_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Nature_of_services_comments = ?,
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

            flash("Purchases payables and payments - Enature of services (Income tax considerations (if applicable) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# B). Process Flow: Need for procurement/ Budget management
def insert_purchase_payable_services_need_for_procurement_and_budget_management(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(2, 4)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(2, 4)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(2, 4)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(2, 4)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(2, 4)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(2, 4)]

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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
                SET 
                    Audit_Plan_Need_for_procurement_Computerised_System = ?,
                    Audit_Plan_Need_for_procurement_Document_the_process = ?,
                    Audit_Plan_Need_for_procurement_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Need_for_procurement_Any_non_compliance = ?,
                    Audit_Plan_Need_for_procurement_specify_if_yes_if_yes = ?,
                    Audit_Plan_Need_for_procurement_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Need_for_procurement_comments = ?,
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

            flash("Purchases payables and payments - Flow: Need for procurement/ Budget management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Ordering
def insert_purchase_payable_services_ordering(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 6)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 6)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 6)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 6)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 6)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(4, 6)]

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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
                SET 
                    Audit_Plan_Ordering_Computerised_System = ?,
                    Audit_Plan_Ordering_Document_the_process = ?,
                    Audit_Plan_Ordering_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Ordering_Any_non_compliance = ?,
                    Audit_Plan_Ordering_specify_if_yes_if_yes = ?,
                    Audit_Plan_Ordering_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Ordering_comments= ?,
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

            flash("Purchases payables and payments - Flow: Ordering successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Receiving
def insert_purchase_payable_services_Receiving(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(6, 8)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(6, 8)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(6, 8)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(6, 8)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(6, 8)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(6, 8)]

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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services]
                SET 
                    Audit_Plan_Receiving_Computerised_System = ?,
                    Audit_Plan_Receiving_Document_the_process = ?,
                    Audit_Plan_Receiving_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Receiving_Any_non_compliance = ?,
                    Audit_Plan_Receiving_specify_if_yes_if_yes = ?,
                    Audit_Plan_Receiving_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Receiving_comments= ?,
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

            flash("Purchases payables and payments - Process Flow: Receiving successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# Payables and Payments

# A). Process Flow: Recording of payable
def insert_purchase_payable_and_payment_recording_of_payment(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
                SET 
                    Audit_Plan_Recording_of_payable_Computerised_System = ?,
                    Audit_Plan_Recording_of_payable_Document_the_process = ?,
                    Audit_Plan_Recording_of_payable_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_of_payable_Any_non_compliance = ?,
                    Audit_Plan_Receiving_specify_if_yes_if_yes = ?,
                    Audit_Plan_Recording_of_payable_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_of_payable_comments= ?,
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

            flash("Purchases payables and payments - Recording of payable successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    

# B). Process Flow: Controls over EFT
def insert_purchase_payable_and_payment_controls_over_eft(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
                SET 
                    Audit_Plan_Controls_over_EFT_Computerised_System = ?,
                    Audit_Plan_Controls_over_EFT_Document_the_process = ?,
                    Audit_Plan_Controls_over_EFT_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Controls_over_EFT_Any_non_compliance = ?,
                    Audit_Plan_Controls_over_EFT_if_yes_if_yes = ?,
                    Audit_Plan_Controls_over_EFT_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Controls_over_EFT_comments= ?,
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

            flash("Purchases payables and payments - Controls over EFT successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# C). Process Flow: Making the EFT
def insert_purchase_payable_and_payment_making_the_eft(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
                SET 
                    Audit_Plan_Making_the_EFT_Computerised_System = ?,
                    Audit_Plan_Making_the_EFT_Document_the_process = ?,
                    Audit_Plan_Making_the_EFT_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Making_the_EFT_Any_non_compliance = ?,
                    Audit_Plan_Making_the_EFT_specify_if_yes_if_yes = ?,
                    Audit_Plan_Making_the_EFT_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Making_the_EFT_comments = ?,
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

            flash("Purchases payables and payments - Making the EFT successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# D). Process Flow: Recording of Payments
def insert_purchase_payable_and_payment_recording_of_payment_flow(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 6)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 6)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 6)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 6)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 6)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(4, 6)]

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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
                SET 
                    Audit_Plan_Recording_of_Payments_Computerised_System = ?,
                    Audit_Plan_Recording_of_Payments_Document_the_process = ?,
                    Audit_Plan_Recording_of_Payments_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_of_Payments_Any_non_compliance = ?,
                    Audit_Plan_Recording_of_Payments_specify_if_yes_if_yes = ?,
                    Audit_Plan_Recording_of_Payments_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_of_Payments_comments = ?,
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

            flash("Purchases payables and payments - Recording of Payments successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

# E). Process Flow: Income tax considerations - Deductions (if applicable)
def insert_purchase_payable_and_payment_income_tax_consideratons_and_deductions_if_applicable(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–4)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(6, 8)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(6, 8)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(6, 8)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(6, 8)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(6, 8)]
            hyperlink_values = [data.get(f"hyperlink_{i}", "") for i in range(6, 8)]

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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment]
                SET 
                    Audit_Plan_Income_tax_considerations_Computerised_System = ?,
                    Audit_Plan_Income_tax_considerations_Document_the_process = ?,
                    Audit_Plan_Income_tax_considerations_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Income_tax_considerations_Any_non_compliance = ?,
                    Audit_Plan_Income_tax_considerations_specify_if_yes_if_yes = ?,
                    Audit_Plan_Income_tax_considerations_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Income_tax_considerations_comments = ?,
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

            flash("Purchases payables and payments - Income tax considerations - Deductions (if applicable) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    

def update_all_purchase_payable_and_payment_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services": [
            'Audit_Plan_Nature_of_services_Computerised_System',
            'Audit_Plan_Nature_of_services_Document_the_process',
            'Audit_Plan_Nature_of_services_Document_the_walkthrough_performed',
            'Audit_Plan_Nature_of_services_Any_non_compliance',
            'Audit_Plan_Nature_of_services_specify_if_yes_if_yes',
            'Audit_Plan_Nature_of_services_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Nature_of_services_comments',
            'Audit_Plan_Need_for_procurement_Computerised_System',
            'Audit_Plan_Need_for_procurement_Document_the_process',
            'Audit_Plan_Need_for_procurement_Document_the_walkthrough_performed',
            'Audit_Plan_Need_for_procurement_Any_non_compliance',
            'Audit_Plan_Need_for_procurement_specify_if_yes_if_yes',
            'Audit_Plan_Need_for_procurement_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Need_for_procurement_comments',
            'Audit_Plan_Ordering_Computerised_System',
            'Audit_Plan_Ordering_Document_the_process',
            'Audit_Plan_Ordering_Document_the_walkthrough_performed',
            'Audit_Plan_Ordering_Any_non_compliance',
            'Audit_Plan_Ordering_specify_if_yes_if_yes',
            'Audit_Plan_Ordering_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Ordering_comments',
            'Audit_Plan_Receiving_Computerised_System',
            'Audit_Plan_Receiving_Document_the_process',
            'Audit_Plan_Receiving_Document_the_walkthrough_performed',
            'Audit_Plan_Receiving_Any_non_compliance',
            'Audit_Plan_Receiving_specify_if_yes_if_yes',
            'Audit_Plan_Receiving_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Receiving_comments'
        ],
        "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment": [
            'Audit_Plan_Recording_of_payable_Computerised_System',
            'Audit_Plan_Recording_of_payable_Document_the_process',
            'Audit_Plan_Recording_of_payable_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_of_payable_Any_non_compliance',
            'Audit_Plan_Receiving_specify_if_yes_if_yes',
            'Audit_Plan_Recording_of_payable_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Recording_of_payable_comments',
            'Audit_Plan_Controls_over_EFT_Computerised_System',
            'Audit_Plan_Controls_over_EFT_Document_the_process',
            'Audit_Plan_Controls_over_EFT_Document_the_walkthrough_performed',
            'Audit_Plan_Controls_over_EFT_Any_non_compliance',
            'Audit_Plan_Controls_over_EFT_if_yes_if_yes',
            'Audit_Plan_Controls_over_EFT_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Controls_over_EFT_comments',
            'Audit_Plan_Making_the_EFT_Computerised_System',
            'Audit_Plan_Making_the_EFT_Document_the_process',
            'Audit_Plan_Making_the_EFT_Document_the_walkthrough_performed',
            'Audit_Plan_Making_the_EFT_Any_non_compliance',
            'Audit_Plan_Making_the_EFT_specify_if_yes_if_yes',
            'Audit_Plan_Making_the_EFT_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Making_the_EFT_comments',
            'Audit_Plan_Recording_of_Payments_Computerised_System',
            'Audit_Plan_Recording_of_Payments_Document_the_process',
            'Audit_Plan_Recording_of_Payments_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_of_Payments_Any_non_compliance',
            'Audit_Plan_Recording_of_Payments_specify_if_yes_if_yes',
            'Audit_Plan_Recording_of_Payments_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Recording_of_Payments_comments',
            'Audit_Plan_Income_tax_considerations_Computerised_System',
            'Audit_Plan_Income_tax_considerations_Document_the_process',
            'Audit_Plan_Income_tax_considerations_Document_the_walkthrough_performed',
            'Audit_Plan_Income_tax_considerations_Any_non_compliance',
            'Audit_Plan_Income_tax_considerations_specify_if_yes_if_yes',
            'Audit_Plan_Income_tax_considerations_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Income_tax_considerations_comments'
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
        flash("All sections under Purchases payables and payments completed. Status updated to 'Performed'.", "success")
    else:
        flash("Some required fields are still missing. Please complete all sections before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()

