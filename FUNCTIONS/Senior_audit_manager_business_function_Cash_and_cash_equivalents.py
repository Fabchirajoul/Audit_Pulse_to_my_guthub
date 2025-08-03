from datetime import datetime
from flask import request, session, flash 
from db_utils import get_db_connection


# Inserting auditee record
from datetime import datetime

def insert_auditee_into_all_cash_equivalence_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Cash and cash equivalents"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence",
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments",
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits"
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


    
    



def fetch_existing_auditee_info(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence": "cash",
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments": "investment",
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits": "deposits"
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






# New Bank and Cash Balances
def insert_new_bank_and_cash_balances(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
                SET 
                    Audit_Plan_New_Bank_and_Cash_Balances_Legislative_Requirements = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_Computerised_System = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_Document_the_process = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_Document_the_walkthrough_performed = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_Any_non_compliance = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_New_Bank_and_Cash_Balances_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Cash and cash equivalents - New Bank and Cash Balances successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
# B). Process Flow: Recordings
def insert_Recordings(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("Audit_Plan_Recordings_Any_non_compliance")
    wp_link = data.get("Audit_Plan_Recordings_to_non_compliance_WP")
    comment = data.get("Audit_Plan_Recordings_comments")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
                SET 
                    Audit_Plan_Recordings_Legislative_Requirements = ?,
                    Audit_Plan_Recordings_Computerised_System = ?,
                    Audit_Plan_Recordings_Document_the_process = ?,
                    Audit_Plan_Recordings_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recordings_Any_non_compliance = ?,
                    Audit_Plan_Recordings_to_non_compliance_WP = ?,
                    Audit_Plan_Recordings_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Cash and cash equivalents - Recordings successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# C). Process Flow: Reconsiling
def insert_Reconsiling(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
                SET 
                    Audit_Plan_Reconsiling_Legislative_Requirements = ?,
                    Audit_Plan_Reconsiling_Computerised_System = ?,
                    Audit_Plan_Reconsiling_Document_the_process = ?,
                    Audit_Plan_Reconsiling_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Reconsiling_Any_non_compliance = ?,
                    Audit_Plan_Reconsiling_to_non_compliance_WP = ?,
                    Audit_Plan_Reconsiling_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Cash and cash equivalents -  Reconsiling successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# D). Process Flow: Saveguarding of cash and its equivalence
def insert_Raveguarding_of_cash_and_its_equivalence(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence]
                SET 
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Legislative_Requirements = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Computerised_System = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Document_the_process = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Any_non_compliance = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_to_non_compliance_WP = ?,
                    Audit_Plan_Saveguarding_of_cash_and_its_equivalence_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Cash and cash equivalents - Saveguarding of cash and its equivalence successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# Short Term Deposits
# A). Process Flow: New deposits
def insert_short_term_deposits_new_deposits(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
                SET 
                    Audit_Plan_New_deposits_Legislative_Requirements = ?,
                    Audit_Plan_New_deposits_Computerised_System = ?,
                    Audit_Plan_New_deposits_Document_the_process = ?,
                    Audit_Plan_New_deposits_Document_the_walkthrough_performed = ?,
                    Audit_Plan_New_deposits_Any_non_compliance = ?,
                    Audit_Plan_New_deposits_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_New_deposits_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Short Term Deposits - New Deposits successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# B). Process Flow: Withdrawals
def insert_short_term_deposits_Withdrawals(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
                SET 
                    Audit_Plan_Withdrawals_Legislative_Requirements = ?,
                    Audit_Plan_Withdrawals_Computerised_System = ?,
                    Audit_Plan_Withdrawals_Document_the_process = ?,
                    Audit_Plan_Withdrawals_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Withdrawals_Any_non_compliance = ?,
                    Audit_Plan_Withdrawals_to_non_compliance_WP = ?,
                    Audit_Plan_Withdrawals_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Short Term Deposits - Withdrawals saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# C). Process Flow: Recording
def insert_short_term_deposits_Recording(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
                SET 
                    Audit_Plan_Recording_Legislative_Requirements = ?,
                    Audit_Plan_Recording_Computerised_System = ?,
                    Audit_Plan_Recording_Document_the_process = ?,
                    Audit_Plan_Recording_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_Any_non_compliance = ?,
                    Audit_Plan_Recording_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Short Term Deposits - Recording saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# D). Process Flow: Reconciling
def insert_short_term_deposits_Reconciling(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits]
                SET 
                    Audit_Plan_Reconciling_Legislative_Requirements = ?,
                    Audit_Plan_Reconciling_Computerised_System = ?,
                    Audit_Plan_Reconciling_Document_the_process = ?,
                    Audit_Plan_Reconciling_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Reconcilinge_Any_non_compliance = ?,
                    Audit_Plan_Reconciling_to_non_compliance_WP = ?,
                    Audit_Plan_Reconciling_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Short Term Deposits - Reconciling saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# Investments
# A). Process Flow: Management of investments
def insert_Investments_management_of_investments(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("New Bank and Cash Balances Any non-compliance with legislation")
    wp_link = data.get("New Bank and Cash Balances Hyperlink to non-compliance WP")
    comment = data.get("New Bank and Cash Balances comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # If mandatory fields are not filled, show flash
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
                SET 
                    Audit_Plan_Management_of_investments_Legislative_Requirements = ?,
                    Audit_Plan_Management_of_investments_Computerised_System = ?,
                    Audit_Plan_Management_of_investments_Document_the_process = ?,
                    Audit_Plan_Management_of_investments_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Management_of_investments_Any_non_compliance = ?,
                    Audit_Plan_Management_of_investments_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Management_of_investments_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Investments - Management of investments saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# B). Process Flow: New investments
def insert_Investments_new_investments(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Correct keys now match the HTML form input `name` attributes
    legislative = data.get("Audit_Plan_New_investments_Legislative_Requirements")
    system = data.get("Audit_Plan_New_investments_Computerised_System")
    process = data.get("Audit_Plan_New_investments_Document_the_process")
    walkthrough = data.get("Audit_Plan_New_investments_Document_the_walkthrough_performed")
    non_compliance = data.get("Audit_Plan_New_investments_Any_non_compliance")
    wp_link = data.get("Audit_Plan_New_investments_to_non_compliance_WP")
    comment = data.get("Audit_Plan_New_investments_comments")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        # Require core metadata fields before update
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
                SET 
                    Audit_Plan_New_investments_Legislative_Requirements = ?,
                    Audit_Plan_New_investments_Computerised_System = ?,
                    Audit_Plan_New_investments_Document_the_process = ?,
                    Audit_Plan_New_investments_Document_the_walkthrough_performed = ?,
                    Audit_Plan_New_investments_Any_non_compliance = ?,
                    Audit_Plan_New_investments_to_non_compliance_WP = ?,
                    Audit_Plan_New_investments_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Investments - New investments saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# C). Process Flow: Withdrawals
def insert_Investments_withdrawals(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values using correct field names
    legislative = data.get("Audit_Plan_Withdrawals_Legislative_Requirements")
    system = data.get("Audit_Plan_Withdrawals_Computerised_System")
    process = data.get("Audit_Plan_Withdrawals_Document_the_process")
    walkthrough = data.get("Audit_Plan_Withdrawals_Document_the_walkthrough_performed")
    non_compliance = data.get("Audit_Plan_Withdrawals_Any_non_compliance")
    wp_link = data.get("Audit_Plan_Withdrawals_to_non_compliance_WP")
    comment = data.get("Audit_Plan_Withdrawals_comments")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
                SET 
                    Audit_Plan_Withdrawals_Legislative_Requirements = ?,
                    Audit_Plan_Withdrawals_Computerised_System = ?,
                    Audit_Plan_Withdrawals_Document_the_process = ?,
                    Audit_Plan_Withdrawals_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Withdrawals_Any_non_compliance = ?,
                    Audit_Plan_Withdrawals_to_non_compliance_WP = ?,
                    Audit_Plan_Withdrawals_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Investments - Withdrawals saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# D). Process Flow: Recording
def insert_investments_recordings(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from form keys matching database columns
    legislative = data.get("Audit_Plan_Recording_Legislative_Requirements")
    system = data.get("Audit_Plan_Recording_Computerised_System")
    process = data.get("Audit_Plan_Recording_Document_the_process")
    walkthrough = data.get("Audit_Plan_Recording_Document_the_walkthrough_performed")
    non_compliance = data.get("Audit_Plan_Recording_Any_non_compliance")
    wp_link = data.get("Audit_Plan_Recording_to_non_compliance_WP")
    comment = data.get("Audit_Plan_Recording_comments")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
                SET 
                    Audit_Plan_Recording_Legislative_Requirements = ?,
                    Audit_Plan_Recording_Computerised_System = ?,
                    Audit_Plan_Recording_Document_the_process = ?,
                    Audit_Plan_Recording_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Recording_Any_non_compliance = ?,
                    Audit_Plan_Recording_to_non_compliance_WP = ?,
                    Audit_Plan_Recording_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Investments - Recording saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# E). Process Flow: Reconciling
def insert_investments_Reconciling(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Correct field names from form
    legislative = data.get("Audit_Plan_Reconciling_Legislative_Requirements")
    system = data.get("Audit_Plan_Reconciling_Computerised_System")
    process = data.get("Audit_Plan_Reconciling_Document_the_process")
    walkthrough = data.get("Audit_Plan_Reconciling_Document_the_walkthrough_performed")
    non_compliance = data.get("Audit_Plan_Reconciling_Any_non_compliance")
    wp_link = data.get("Audit_Plan_Reconciling_to_non_compliance_WP")
    comment = data.get("Audit_Plan_Reconciling_comments")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments]
                SET 
                    Audit_Plan_Reconciling_Legislative_Requirements = ?,
                    Audit_Plan_Reconciling_Computerised_System = ?,
                    Audit_Plan_Reconciling_Document_the_process = ?,
                    Audit_Plan_Reconciling_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Reconciling_Any_non_compliance = ?,
                    Audit_Plan_Reconciling_to_non_compliance_WP = ?,
                    Audit_Plan_Reconciling_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Investments - Reconciling saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# Mark all as complete 
def update_all_cash_and_cash_equivalents_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence": [
            'Audit_Plan_New_Bank_and_Cash_Balances_Legislative_Requirements',
            'Audit_Plan_New_Bank_and_Cash_Balances_Computerised_System',
            'Audit_Plan_New_Bank_and_Cash_Balances_Document_the_process',
            'Audit_Plan_New_Bank_and_Cash_Balances_Document_the_walkthrough_performed',
            'Audit_Plan_New_Bank_and_Cash_Balances_Any_non_compliance',
            'Audit_Plan_New_Bank_and_Cash_Balances_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_New_Bank_and_Cash_Balances_comments',
            'Audit_Plan_Recordings_Legislative_Requirements',
            'Audit_Plan_Recordings_Computerised_System',
            'Audit_Plan_Recordings_Document_the_process',
            'Audit_Plan_Recordings_Document_the_walkthrough_performed',
            'Audit_Plan_Recordings_Any_non_compliance',
            'Audit_Plan_Recordings_to_non_compliance_WP',
            'Audit_Plan_Recordings_comments',
            'Audit_Plan_Reconsiling_Legislative_Requirements',
            'Audit_Plan_Reconsiling_Computerised_System',
            'Audit_Plan_Reconsiling_Document_the_process',
            'Audit_Plan_Reconsiling_Document_the_walkthrough_performed',
            'Audit_Plan_Reconsiling_Any_non_compliance',
            'Audit_Plan_Reconsiling_to_non_compliance_WP',
            'Audit_Plan_Reconsiling_comments',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Legislative_Requirements',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Computerised_System',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Document_the_process',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Document_the_walkthrough_performed',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_Any_non_compliance',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_to_non_compliance_WP',
            'Audit_Plan_Saveguarding_of_cash_and_its_equivalence_comments'
        ],
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments": [
            'Audit_Plan_Management_of_investments_Legislative_Requirements',
            'Audit_Plan_New_investments_Computerised_System',
            'Audit_Plan_New_investments_Document_the_process',
            'Audit_Plan_New_investments_Document_the_walkthrough_performed',
            'Audit_Plan_New_investments_Any_non_compliance',
            'Audit_Plan_New_investments_to_non_compliance_WP',
            'Audit_Plan_New_investments_comments',
            'Audit_Plan_Withdrawals_Legislative_Requirements',
            'Audit_Plan_Withdrawals_Computerised_System',
            'Audit_Plan_Withdrawals_Document_the_process',
            'Audit_Plan_Withdrawals_Document_the_walkthrough_performed',
            'Audit_Plan_Withdrawals_Any_non_compliance',
            'Audit_Plan_Withdrawals_to_non_compliance_WP',
            'Audit_Plan_Withdrawals_comments',
            'Audit_Plan_Recording_Legislative_Requirements',
            'Audit_Plan_Recording_Computerised_System',
            'Audit_Plan_Recording_Document_the_process',
            'Audit_Plan_Recording_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_Any_non_compliance',
            'Audit_Plan_Recording_to_non_compliance_WP',
            'Audit_Plan_Recording_comments',
            'Audit_Plan_Reconciling_Legislative_Requirements',
            'Audit_Plan_Reconciling_Computerised_System',
            'Audit_Plan_Reconciling_Document_the_process',
            'Audit_Plan_Reconciling_Document_the_walkthrough_performed',
            'Audit_Plan_Reconciling_Any_non_compliance',
            'Audit_Plan_Reconciling_to_non_compliance_WP',
            'Audit_Plan_Reconciling_comments'
        ],
        "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits": [
            'Audit_Plan_New_deposits_Legislative_Requirements',
            'Audit_Plan_New_deposits_Computerised_System',
            'Audit_Plan_New_deposits_Document_the_process',
            'Audit_Plan_New_deposits_Document_the_walkthrough_performed',
            'Audit_Plan_New_deposits_Any_non_compliance',
            'Audit_Plan_New_deposits_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_New_deposits_comments',
            'Audit_Plan_Withdrawals_Legislative_Requirements',
            'Audit_Plan_Withdrawals_Computerised_System',
            'Audit_Plan_Withdrawals_Document_the_process',
            'Audit_Plan_Withdrawals_Document_the_walkthrough_performed',
            'Audit_Plan_Withdrawals_Any_non_compliance',
            'Audit_Plan_Withdrawals_to_non_compliance_WP',
            'Audit_Plan_Withdrawals_comments',
            'Audit_Plan_Recording_Legislative_Requirements',
            'Audit_Plan_Recording_Computerised_System',
            'Audit_Plan_Recording_Document_the_process',
            'Audit_Plan_Recording_Document_the_walkthrough_performed',
            'Audit_Plan_Recording_Any_non_compliance',
            'Audit_Plan_Recording_to_non_compliance_WP',
            'Audit_Plan_Recording_comments',
            'Audit_Plan_Reconciling_Legislative_Requirements',
            'Audit_Plan_Reconciling_Computerised_System',
            'Audit_Plan_Reconciling_Document_the_process',
            'Audit_Plan_Reconciling_Document_the_walkthrough_performed',
            'Audit_Plan_Reconcilinge_Any_non_compliance',
            'Audit_Plan_Reconciling_to_non_compliance_WP',
            'Audit_Plan_Reconciling_comments'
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
        flash("All sections under Cash and Cash Equivalents completed. Status updated to 'Performed'.", "success")
    else:
        flash("Some required fields are still missing. Please complete all sections before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()