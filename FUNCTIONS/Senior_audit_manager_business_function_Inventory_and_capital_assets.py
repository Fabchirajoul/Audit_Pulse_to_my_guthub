from datetime import datetime
from flask import request, session, flash 
from db_utils import get_db_connection


# Inserting auditee record
from datetime import datetime


def fetch_existing_auditee_info_inventory(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test": "capital_test",
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory": "inventory",
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors": "correction_test_errors"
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



def insert_auditee_into_all_inventory_and_capital_asset_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Inventory and capital assets"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors",
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory"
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
    
    # Capital Test
    
    # A). Process Flow: Asset management
def insert_asset_management_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("asset_management_comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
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
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_Asset_management_Legislative_Requirements = ?,
                    Audit_Plan_Asset_management_Computerised_System = ?,
                    Audit_Plan_Asset_management_Document_the_process = ?,
                    Audit_Plan_Asset_management_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Asset_management_Any_non_compliance= ?,
                    Audit_Plan_Asset_management_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Asset_management_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Asset management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
    # B). Process Flow: Construction (If Applicable)
def insert_construction_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Pull values from data dictionary
    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("construction_comment")

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_Construction_Legislative_Requirements = ?,
                    Audit_Plan_Construction_Computerised_System = ?,
                    Audit_Plan_Construction_Document_the_process = ?,
                    Audit_Plan_Construction_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Construction_Any_non_compliance = ?,
                    Audit_Plan_Construction_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Construction_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Construction (If Applicable) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    # C.) Process Flow: Inventory counts and reconciliation
def insert_asset_count_and_reconcilliation_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("asset_counts_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_Asset_Counts_and_Reconciliation_Legislative_Requirements = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_Computerised_System = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_Document_the_process = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_Any_non_compliance = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Asset_Counts_and_Reconciliation_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory Management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    # D). Process Flow: Valuation of Capital Assets
def insert_valuation_of_capital_asset_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("valuation_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_valuation_of_Capital_Assets_Legislative_Requirements = ?,
                    Audit_Plan_valuation_of_Capital_Assets_Computerised_System = ?,
                    Audit_Plan_valuation_of_Capital_Assets_Document_the_process = ?,
                    Audit_Plan_valuation_of_Capital_Assets_Document_the_walkthrough_performed = ?,
                    Audit_Plan_valuation_of_Capital_Assets_Any_non_compliance = ?,
                    Audit_Plan_valuation_of_Capital_Assets_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_valuation_of_Capital_Assets_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Valuation of Capital Assets successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
      

#  D.) Process Flow: Inventory Management 
def insert_inventory_management_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("inventory_management_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Inventory_Management_Legislative_Requirements = ?,
                    Audit_Plan_Inventory_Management_Computerised_System = ?,
                    Audit_Plan_Inventory_Management_Document_the_process = ?,
                    Audit_Plan_Inventory_Management_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Inventory_Management_Any_non_compliance = ?,
                    Audit_Plan_Inventory_Management_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Inventory_Management_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory Management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    

    # E). Process Flow: Income tax considerations - capital allowances (if applicable)
def insert_income_tax_consideration_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("income_tax_considerations_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_Income_tax_considerations_Legislative_Requirements = ?,
                    Audit_Plan_Income_tax_considerations_Computerised_System = ?,
                    Audit_Plan_Income_tax_considerations_Document_the_process = ?,
                    Audit_Plan_Income_tax_considerations_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Income_tax_considerations_Any_non_compliance = ?,
                    Audit_Plan_Income_tax_considerations_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Income_tax_considerations_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Income tax considerations - capital allowances (if applicable) successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



  
    
    # F). Process Flow: Derecognition of assets
def insert_derecognization_of_asset_Inventory_and_capital_assets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("derecognition_assets_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
                SET 
                    Audit_Plan_Derecognition_of_assets_Legislative_Requirements = ?,
                    Audit_Plan_Derecognition_of_assets_Computerised_System = ?,
                    Audit_Plan_Derecognition_of_assets_Document_the_process = ?,
                    Audit_Plan_Derecognition_of_assets_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Derecognition_of_assets_Any_non_compliance = ?,
                    Audit_Plan_Derecognition_of_assets_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Derecognition_of_assets_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Derecognition of assets successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

    
# Inventory

# A).Inventory recognition
def insert_inventory_recognition_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("inventory_recognition_comment")  # ✅ Fixed field name

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Inventory_recognition_Legislative_Requirements = ?,
                    Audit_Plan_Inventory_recognition_Computerised_System = ?,
                    Audit_Plan_Inventory_recognition_Document_the_process = ?,
                    Audit_Plan_Inventory_recognition_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Inventory_recognition_Any_non_compliance = ?,
                    Audit_Plan_Inventory_recognition_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Inventory_recognition_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory recognition successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# B.) Process Flow: Production
def insert_production_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("production_comment")  # ✅ Correct comment key

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Production_Legislative_Requirements = ?,
                    Audit_Plan_Production_Computerised_System = ?,
                    Audit_Plan_Production_Document_the_process = ?,
                    Audit_Plan_Production_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Production_Any_non_compliance = ?,
                    Audit_Plan_Production_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Production_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Production successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()













# C.) Process Flow: Inventory Management
def insert_dinventory_management_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("management Comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record
        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Inventory_Management_Legislative_Requirements = ?,
                    Audit_Plan_Inventory_Management_Computerised_System = ?,
                    Audit_Plan_Inventory_Management_Document_the_process = ?,
                    Audit_Plan_Inventory_Management_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Inventory_Management_Any_non_compliance = ?,
                    Audit_Plan_Inventory_Management_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Inventory_Management_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory Management successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

















# D.) Process Flow: Inventory counts and reconciliation
def insert_inventory_count_and_reconcilliation_inventory(data, audit_plan_name, carried_out_by):

    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("inventory_counts_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Inventory_counts_and_reconciliation_Legislative_Requirements = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_Computerised_System = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_Document_the_process = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_Any_non_compliance = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Inventory_counts_and_reconciliation_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory Counts and Reconciliation successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
















# E.) Process Flow: Inventory Valuation
def insert_inventory_valuation_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("valuation_comment")  # corrected to match updated textarea name

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Inventory_Valuation_Legislative_Requirements = ?,
                    Audit_Plan_Inventory_Valuation_Computerised_System = ?,
                    Audit_Plan_Inventory_Valuation_Document_the_process = ?,
                    Audit_Plan_Inventory_Valuation_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Inventory_Valuation_Any_non_compliance = ?,
                    Audit_Plan_Inventory_Valuation_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Inventory_Valuation_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Inventory Valuation successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# F. Process Flow: Derecognition of assets
def insert_derecognization_of_asset_Inventory_and_inventory(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("derecognition_assets_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
                SET 
                    Audit_Plan_Derecognition_of_assets_Legislative_Requirements = ?,
                    Audit_Plan_Derecognition_of_assets_Computerised_System = ?,
                    Audit_Plan_Derecognition_of_assets_Document_the_process = ?,
                    Audit_Plan_Derecognition_of_assets_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Derecognition_of_assets_Any_non_compliance = ?,
                    Audit_Plan_Derecognition_of_assets_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Derecognition_of_assets_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Derecognition of assets successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# Correction of Errors

# A). Process Flow: Detection of errors
def insert_detection_of_errors_correction_test_errors(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("detection_of_errors_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors]
                SET 
                    Audit_Plan_Detection_of_errors_Legislative_Requirements = ?,
                    Audit_Plan_Detection_of_errors_Computerised_System = ?,
                    Audit_Plan_Detection_of_errors_Document_the_process = ?,
                    Audit_Plan_Detection_of_errors_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Detection_of_errors_Any_non_compliance = ?,
                    Audit_Plan_Detection_of_errors_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Detection_of_errors_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Detection of errors successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()

    

#  B). Process Flow: Correction of errors
def insert_correction_of_errors_correction_test_errors(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    legislative = data.get("legislative_requirements_inventory")
    system = data.get("computerised_system_inventory")
    process = data.get("process_response_inventory")
    walkthrough = data.get("walkthrough_inventory")
    non_compliance = data.get("non_compliance_inventory")
    wp_link = data.get("hyperlink_inventory")
    comment = data.get("correction_of_errors_comment")

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors]
                SET 
                    Audit_Plan_Correction_of_errors_Legislative_Requirements = ?,
                    Audit_Plan_Correction_of_errors_Computerised_System = ?,
                    Audit_Plan_Correction_of_errors_Document_the_process = ?,
                    Audit_Plan_Correction_of_errors_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Correction_of_errors_Any_non_compliance = ?,
                    Audit_Plan_Correction_of_errors_Hyperlink_to_non_compliance_WP = ?,
                    Audit_Plan_Correction_of_errors_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                legislative, system, process, walkthrough,
                non_compliance, wp_link, comment, audit_plan_name
            ))
            flash("Inventory and capital assets - Correction of errors successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
    
def update_all_inventory_and_capital_assets_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory": [
            'Audit_Plan_Inventory_recognition_Legislative_Requirements',
            'Audit_Plan_Inventory_recognition_Computerised_System',
            'Audit_Plan_Inventory_recognition_Document_the_process',
            'Audit_Plan_Inventory_recognition_Document_the_walkthrough_performed',
            'Audit_Plan_Inventory_recognition_Any_non_compliance',
            'Audit_Plan_Inventory_recognition_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Inventory_recognition_comments',
            'Audit_Plan_Production_Legislative_Requirements',
            'Audit_Plan_Production_Computerised_System',
            'Audit_Plan_Production_Document_the_process',
            'Audit_Plan_Production_Document_the_walkthrough_performed',
            'Audit_Plan_Production_Any_non_compliance',
            'Audit_Plan_Production_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Production_comments',
            'Audit_Plan_Inventory_Management_Legislative_Requirements',
            'Audit_Plan_Inventory_Management_Computerised_System',
            'Audit_Plan_Inventory_Management_Document_the_process',
            'Audit_Plan_Inventory_Management_Document_the_walkthrough_performed',
            'Audit_Plan_Inventory_Management_Any_non_compliance',
            'Audit_Plan_Inventory_Management_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Inventory_Management_comments',
            'Audit_Plan_Inventory_counts_and_reconciliation_Legislative_Requirements',
            'Audit_Plan_Inventory_counts_and_reconciliation_Computerised_System',
            'Audit_Plan_Inventory_counts_and_reconciliation_Document_the_process',
            'Audit_Plan_Inventory_counts_and_reconciliation_Document_the_walkthrough_performed',
            'Audit_Plan_Inventory_counts_and_reconciliation_Any_non_compliance',
            'Audit_Plan_Inventory_counts_and_reconciliation_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Inventory_counts_and_reconciliation_comments',
            'Audit_Plan_Inventory_Valuation_Legislative_Requirements',
            'Audit_Plan_Inventory_Valuation_Computerised_System',
            'Audit_Plan_Inventory_Valuation_Document_the_process',
            'Audit_Plan_Inventory_Valuation_Document_the_walkthrough_performed',
            'Audit_Plan_Inventory_Valuation_Any_non_compliance',
            'Audit_Plan_Inventory_Valuation_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Inventory_Valuation_comments',
            'Audit_Plan_Derecognition_of_assets_Legislative_Requirements',
            'Audit_Plan_Derecognition_of_assets_Computerised_System',
            'Audit_Plan_Derecognition_of_assets_Document_the_process',
            'Audit_Plan_Derecognition_of_assets_Document_the_walkthrough_performed',
            'Audit_Plan_Derecognition_of_assets_Any_non_compliance',
            'Audit_Plan_Derecognition_of_assets_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Derecognition_of_assets_comments'
        ],
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors": [
            'Audit_Plan_Detection_of_errors_Legislative_Requirements',
            'Audit_Plan_Detection_of_errors_Computerised_System',
            'Audit_Plan_Detection_of_errors_Document_the_process',
            'Audit_Plan_Detection_of_errors_Document_the_walkthrough_performed',
            'Audit_Plan_Detection_of_errors_Any_non_compliance',
            'Audit_Plan_Detection_of_errors_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Detection_of_errors_comments',
            'Audit_Plan_Correction_of_errors_Legislative_Requirements',
            'Audit_Plan_Correction_of_errors_Computerised_System',
            'Audit_Plan_Correction_of_errors_Document_the_process',
            'Audit_Plan_Correction_of_errors_Document_the_walkthrough_performed',
            'Audit_Plan_Correction_of_errors_Any_non_compliance',
            'Audit_Plan_Correction_of_errors_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Correction_of_errors_comments'
        ],
        "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test": [
            'Audit_Plan_Asset_management_Legislative_Requirements',
            'Audit_Plan_Asset_management_Computerised_System',
            'Audit_Plan_Asset_management_Document_the_process',
            'Audit_Plan_Asset_management_Document_the_walkthrough_performed',
            'Audit_Plan_Asset_management_Any_non_compliance',
            'Audit_Plan_Asset_management_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Asset_management_comments',
            'Audit_Plan_Construction_Legislative_Requirements',
            'Audit_Plan_Construction_Computerised_System',
            'Audit_Plan_Construction_Document_the_process',
            'Audit_Plan_Construction_Document_the_walkthrough_performed',
            'Audit_Plan_Construction_Any_non_compliance',
            'Audit_Plan_Construction_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Construction_comments',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Legislative_Requirements',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Computerised_System',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Document_the_process',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Document_the_walkthrough_performed',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Any_non_compliance',
            'Audit_Plan_Asset_Counts_and_Reconciliation_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Asset_Counts_and_Reconciliation_comments',
            'Audit_Plan_valuation_of_Capital_Assets_Legislative_Requirements',
            'Audit_Plan_valuation_of_Capital_Assets_Computerised_System',
            'Audit_Plan_valuation_of_Capital_Assets_Document_the_process',
            'Audit_Plan_valuation_of_Capital_Assets_Document_the_walkthrough_performed',
            'Audit_Plan_valuation_of_Capital_Assets_Any_non_compliance',
            'Audit_Plan_valuation_of_Capital_Assets_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_valuation_of_Capital_Assets_comments',
            'Audit_Plan_Income_tax_considerations_Legislative_Requirements',
            'Audit_Plan_Income_tax_considerations_Computerised_System',
            'Audit_Plan_Income_tax_considerations_Document_the_process',
            'Audit_Plan_Income_tax_considerations_Document_the_walkthrough_performed',
            'Audit_Plan_Income_tax_considerations_Any_non_compliance',
            'Audit_Plan_Income_tax_considerations_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Income_tax_considerations_comments',
            'Audit_Plan_Derecognition_of_assets_Legislative_Requirements',
            'Audit_Plan_Derecognition_of_assets_Computerised_System',
            'Audit_Plan_Derecognition_of_assets_Document_the_process',
            'Audit_Plan_Derecognition_of_assets_Document_the_walkthrough_performed',
            'Audit_Plan_Derecognition_of_assets_Any_non_compliance',
            'Audit_Plan_Derecognition_of_assets_Hyperlink_to_non_compliance_WP',
            'Audit_Plan_Derecognition_of_assets_comments'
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
        flash("All sections under Inventory and Capital Assets completed. Status updated to 'Performed'.", "success")
    else:
        flash("Some required fields are still missing. Please complete all sections before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()

