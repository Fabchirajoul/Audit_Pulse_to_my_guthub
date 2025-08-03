from datetime import datetime
from flask import request, session, flash
from db_utils import get_db_connection




def insert_auditee_into_all_strategic_planning_and_budgetting_munis_tables(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()
    initiated_at = datetime.now()

    auditee = data.get("Auditee")
    period_end = data.get("Period_end") or data.get("Period-end")  # Handle possible typo
    date = data.get("Date")
    wp_ref = data.get("WP_reference") or data.get("W/P reference")

    category = "Business Processes"
    sub_category = "Strategic planning and budgeting_Munis"
    status = "Started"

    target_tables = [
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning",
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting"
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
    
    
# Fetch 
def fetch_all_strategic_planning_and_budgetting_munis_info(audit_plan_name: str) -> dict:
    conn = get_db_connection()
    cursor = conn.cursor()

    result = {}

    table_map = {

        
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning" : "Munis_Strategic_Planning",
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting" : "Munis_Planning_and_Budgetting"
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


# Strategic Planning

# A). Process Flow: IDP Planning Process
def insert_Strategic_planning_and_budgeting_Munis_strategic_planning_idp_planning_process(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Collect values from the form (looped 1–3)
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(1, 4)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(1, 4)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(1, 4)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(1, 4)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(1, 4)]

            # Join each group using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)
            comment = data.get("idp_comment", "")

            # Update correct table and columns
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
                SET 
                    Audit_Plan_IDP_Planning_Process_Computerised_System = ?,
                    Audit_Plan_IDP_Planning_Process_Document_the_process = ?,
                    Audit_Plan_IDP_Planning_Process_Document_the_walkthrough_performed = ?,
                    Audit_Plan_IDP_Planning_Process_Any_non_compliance = ?,
                    Audit_Plan_IDP_Planning_Process_specify_if_yes_if_yes = ?,
                    Audit_Plan_IDP_Planning_Process_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("IDP Planning Process successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# B). Process Flow: Drafting the IDP
def insert_Strategic_planning_and_budgeting_Munis_strategic_planning_drafting_the_idp(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # ✅ Range is 4 to 5 for Drafting the IDP
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(4, 6)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(4, 6)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(4, 6)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(4, 6)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(4, 6)]
            comment = data.get("drafting_comment", "")

            # Join using || separator
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
                SET 
                    Audit_Plan_Drafting_the_IDP_Computerised_System = ?,
                    Audit_Plan_Drafting_the_IDP_Document_the_process = ?,
                    Audit_Plan_Drafting_the_IDP_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Drafting_the_IDP_Any_non_compliance = ?,
                    Audit_Plan_Drafting_the_IDP_specify_if_yes_if_yes = ?,
                    Audit_Plan_Drafting_the_IDP_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Drafting the IDP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# C). Process Flow: Adoption of the IDP
def insert_Strategic_planning_and_budgeting_Munis_strategic_planning_adoption_of_the_idp(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Adoption of the IDP spans rows 6–10
            computerised_system_values = [data.get(f"computerized_{i}", "") for i in range(6, 11)]
            document_process_values = [data.get(f"process_{i}", "") for i in range(6, 11)]
            walkthrough_values = [data.get(f"walkthrough_{i}", "") for i in range(6, 11)]
            compliance_values = [data.get(f"compliance_{i}", "") for i in range(6, 11)]
            specify_values = [data.get(f"specify_{i}", "") for i in range(6, 11)]
            comment = data.get("adoption_comment", "")

            # Join using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning]
                SET 
                    Audit_Plan_Adoption_of_the_IDP_Computerised_System = ?,
                    Audit_Plan_Adoption_of_the_IDP_Document_the_process = ?,
                    Audit_Plan_Adoption_of_the_IDP_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Adoption_of_the_IDP_Any_non_compliance = ?,
                    Audit_Plan_Adoption_of_the_IDP_specify_if_yes_if_yes = ?,
                    Audit_Plan_Adoption_of_the_IDP_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Adoption of the IDP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    
# Annual Planning and Budgetting


# A). Implementation of the IDP Comment
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_implementation_of_the_idp_comment(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # Row 1 input (index 1)
            computerised_system_values = [data.get(f"computerized_1", "")]
            document_process_values = [data.get(f"process_1", "")]
            walkthrough_values = [data.get(f"walkthrough_1", "")]
            compliance_values = [data.get(f"compliance_1", "")]
            specify_values = [data.get(f"specify_1", "")]
            comment = data.get("idp_comment", "")

            # Join values using '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Implementation_of_the_IDP_Comment_Computerised_System = ?,
                    Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_process = ?,
                    Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Implementation_of_the_IDP_Comment_Any_non_compliance = ?,
                    Audit_Plan_Implementation_of_the_IDP_Comment_specify_if_yes_if_yes = ?,
                    Audit_Plan_Implementation_of_the_IDP_Comment_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Implementation of the IDP Comment section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()





 
# B). Process Flow: Amendments to the IDP (This will only apply if the IDP was reviewed or amended during the year)
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_ammendment_to_the_idp_only_if_ammended_during_the_year(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            def pad(values, length=8):
                return values + [""] * (length - len(values))

            # ✅ Collect and pad values for i = 2 to 9 (inclusive) => 8 values
            computerised_system_values = pad([data.get(f"computerized_{i}", "").strip() for i in range(2, 10)])
            document_process_values = pad([data.get(f"process_{i}", "").strip() for i in range(2, 10)])
            walkthrough_values = pad([data.get(f"walkthrough_{i}", "").strip() for i in range(2, 10)])
            compliance_values = pad([data.get(f"compliance_{i}", "").strip() for i in range(2, 10)])
            specify_values = pad([data.get(f"specify_{i}", "").strip() for i in range(2, 10)])
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            # ✅ Perform update
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Ammendment_of_the_IDP_Computerised_System = ?,
                    Audit_Plan_Ammendment_of_the_IDP_Document_the_process = ?,
                    Audit_Plan_Ammendment_of_the_IDP_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Ammendment_of_the_IDP_Any_non_compliance = ?,
                    Audit_Plan_Ammendment_of_the_IDP_specify_if_yes_if_yes = ?,
                    Audit_Plan_Ammendment_of_the_IDP_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Amendment to the IDP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()





# C). Process Flow: Drafting the annual budget
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_the_annual_budget(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            index_range = range(10, 11)

            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Drafting_the_annual_budget_Computerised_System = ?,
                    Audit_Plan_Drafting_the_annual_budget_Document_the_process = ?,
                    Audit_Plan_Drafting_the_annual_budget_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Drafting_the_annual_budget_Any_non_compliance = ?,
                    Audit_Plan_Drafting_the_annual_budget_specify_if_yes_if_yes = ?,
                    Audit_Plan_Drafting_the_annual_budget_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                "||".join(computerised_system_values),
                "||".join(document_process_values),
                "||".join(walkthrough_values),
                "||".join(compliance_values),
                "||".join(specify_values),
                comment,
                audit_plan_name
            ))

            flash("Drafting the annual budget section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# D). Process Flow: Approval of the Annual Budget
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_approval_of_the_annual_budget(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Check if record exists
    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            def pad(values, length=8):
                return values + [""] * (length - len(values))

            # ✅ Collect and pad values for i = 2 to 9 (inclusive) => 8 values
            computerised_system_values = pad([data.get(f"computerized_{i}", "").strip() for i in range(11, 13)])
            document_process_values = pad([data.get(f"process_{i}", "").strip() for i in range(11, 13)])
            walkthrough_values = pad([data.get(f"walkthrough_{i}", "").strip() for i in range(11, 13)])
            compliance_values = pad([data.get(f"compliance_{i}", "").strip() for i in range(11, 13)])
            specify_values = pad([data.get(f"specify_{i}", "").strip() for i in range(11, 13)])
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            # ✅ Perform update
            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Approval_of_the_annual_budget_Computerised_System = ?,
                    Audit_Plan_Approval_of_the_annual_budget_Document_the_process = ?,
                    Audit_Plan_Approval_of_the_annual_budget_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Approval_of_the_annual_budget_Any_non_compliance = ?,
                    Audit_Plan_Approval_of_the_annual_budget_specify_if_yes_if_yes = ?,
                    Audit_Plan_Approval_of_the_annual_budget_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Amendment to the IDP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()
    
    


# E). Process Flow: Publication of the Annual Budget
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_publication_of_annual_budget(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            i = 13
            computerized = data.get(f"computerized_{i}", "").strip()
            process = data.get(f"process_{i}", "").strip()
            walkthrough = data.get(f"walkthrough_{i}", "").strip()
            compliance = data.get(f"compliance_{i}", "").strip()
            specify = data.get(f"specify_{i}", "").strip()
            comment = data.get("idp_comment", "").strip()

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Publication_of_the_annual_budget_Computerised_System = ?,
                    Audit_Plan_Publication_of_the_annual_budget_Document_the_process = ?,
                    Audit_Plan_Publication_of_the_annual_budget_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Publication_of_the_annual_budget_Any_non_compliance = ?,
                    Audit_Plan_Publication_of_the_annual_budget_specify_if_yes_if_yes = ?,
                    Audit_Plan_Publication_of_the_annual_budget_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerized,
                process,
                walkthrough,
                compliance,
                specify,
                comment,
                audit_plan_name
            ))

            flash("Publication of the Annual Budget section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()





# F). Process Flow: Development and approval of the SDBIP
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_development_and_approval_of_the_sdbip(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # ✅ Collect values for i = 14 to 19 inclusive
            index_range = range(14, 19)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Development_and_approval_of_the_SDBIP_Computerised_System = ?,
                    Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_process = ?,
                    Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Development_and_approval_of_the_SDBIP_Any_non_compliance = ?,
                    Audit_Plan_Development_and_approval_of_the_SDBIP_specify_if_yes_if_yes = ?,
                    Audit_Plan_Development_and_approval_of_the_SDBIP_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Development and approval of the SDBIP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# G). Process Flow: Revision of the SDBIP
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_revision_of_the_sdbip(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # ✅ Collect values for i = 14 to 19 inclusive
            index_range = range(19, 24)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Revision_of_the_SDBIP_Computerised_System = ?,
                    Audit_Plan_Revision_of_the_SDBIP_Document_the_process = ?,
                    Audit_Plan_Revision_of_the_SDBIP_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Revision_of_the_SDBIP_Any_non_compliance = ?,
                    Audit_Plan_Revision_of_the_SDBIP_specify_if_yes_if_yes = ?,
                    Audit_Plan_Revision_of_the_SDBIP_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Revision of the SDBIP section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# H). Process Flow: Drafting and revision of the adjustment budget
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_and_revision_of_the_adjustment_budget(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # ✅ Collect values for i = 14 to 19 inclusive
            index_range = range(24, 27)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Computerised_System = ?,
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_process = ?,
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Any_non_compliance = ?,
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_specify_if_yes_if_yes = ?,
                    Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Drafting and revision of the adjustment budget section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()



# I). Process Flow: Budget Implementation and monitoring
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_dbudget_implementation_and_monitoring(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            # ✅ Collect values for i = 14 to 19 inclusive
            index_range = range(27, 31)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            # ✅ Join values with '||'
            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Budget_Implementation_and_monitoring_Computerised_System = ?,
                    Audit_Plan_Budget_Implementation_and_monitoring_Document_the_process = ?,
                    Audit_Plan_Budget_Implementation_and_monitoring_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Budget_Implementation_and_monitoring_Any_non_compliance = ?,
                    Audit_Plan_Budget_Implementation_and_monitoring_specify_if_yes_if_yes = ?,
                    Audit_Plan_Budget_Implementation_and_monitoring_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Budget Implementation and monitoring section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()


# J). Process Flow: Reporting on budget implementation
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_reporting_on_the_budget_implementation(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            index_range = range(31, 32)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Reporting_on_budget_implementation_Computerised_System = ?,
                    Audit_Plan_Reporting_on_budget_implementation_Document_the_process = ?,
                    Audit_Plan_RReporting_on_budget_implementation_Document_the_walkthrough_performed = ?,
                    Audit_Plan_RReporting_on_budget_implementation_Any_non_compliance = ?,
                    Audit_Plan_Reporting_on_budget_implementation_specify_if_yes_if_yes = ?,
                    Audit_Plan_Reporting_on_budget_implementation_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Reporting on budget implementation section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()





# K). Process Flow: Annual Planning
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_planning(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            index_range = range(32, 36)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Annual_Planning_Computerised_System = ?,
                    Audit_Plan_Annual_Planning_Document_the_process = ?,
                    Audit_Plan_Annual_Planning_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Annual_Planning_Any_non_compliance = ?,
                    Audit_Plan_Annual_Planning_specify_if_yes_if_yes = ?,
                    Audit_Plan_Annual_Planning_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Annual Planning section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




# L). Process Flow: Annual budgets
def insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_budgets(data, audit_plan_name, carried_out_by):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, Audit_Plan_Auditee, Audit_Plan_Period_End, Audit_Plan_date, Audit_Plan_WP_Reference 
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
        WHERE Audit_Plan_Name = ?
    """, (audit_plan_name,))
    record = cursor.fetchone()

    if record:
        _, auditee, period_end, date, wp_ref = record

        if not (auditee and period_end and date and wp_ref):
            flash("You need to specify the Auditee before updating this section.", "danger")
        else:
            index_range = range(36, 37)
            computerised_system_values = [data.get(f"computerized_{i}", "").strip() for i in index_range]
            document_process_values = [data.get(f"process_{i}", "").strip() for i in index_range]
            walkthrough_values = [data.get(f"walkthrough_{i}", "").strip() for i in index_range]
            compliance_values = [data.get(f"compliance_{i}", "").strip() for i in index_range]
            specify_values = [data.get(f"specify_{i}", "").strip() for i in index_range]
            comment = data.get("idp_comment", "").strip()

            computerised_system = "||".join(computerised_system_values)
            document_process = "||".join(document_process_values)
            walkthrough_performed = "||".join(walkthrough_values)
            non_compliance = "||".join(compliance_values)
            specify_non_compliance = "||".join(specify_values)

            cursor.execute("""
                UPDATE [AuditPlanningDatabase].[dbo].[Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting]
                SET 
                    Audit_Plan_Annual_budgets_Computerised_System = ?,
                    Audit_Plan_Annual_budgets_Document_the_process = ?,
                    Audit_Plan_Annual_budgets_Document_the_walkthrough_performed = ?,
                    Audit_Plan_Annual_budgets_Any_non_compliance = ?,
                    Audit_Plan_Annual_budgets_specify_if_yes_if_yes = ?,
                    Audit_Plan_Annual_budgets_comments = ?,
                    Audit_Plan_Sub_Category_Status = 'Started'
                WHERE Audit_Plan_Name = ?
            """, (
                computerised_system,
                document_process,
                walkthrough_performed,
                non_compliance,
                specify_non_compliance,
                comment,
                audit_plan_name
            ))

            flash("Annual budgets section successfully saved.", "success")
    else:
        flash("You need to specify the Auditee before updating this section.", "danger")

    conn.commit()
    cursor.close()
    conn.close()




def update_all_Strategic_planning_and_budgeting_Munis_to_performed(audit_plan_name):
    conn = get_db_connection()
    cursor = conn.cursor()

    table_checks = {
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting": [
            # A to L Sections
            'Audit_Plan_Implementation_of_the_IDP_Comment_Computerised_System',
            'Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_process',
            'Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_walkthrough_performed',
            'Audit_Plan_Implementation_of_the_IDP_Comment_Any_non_compliance',
            'Audit_Plan_Implementation_of_the_IDP_Comment_specify_if_yes_if_yes',
            'Audit_Plan_Implementation_of_the_IDP_Comment_comments',

            'Audit_Plan_Ammendment_of_the_IDP_Computerised_System',
            'Audit_Plan_Ammendment_of_the_IDP_Document_the_process',
            'Audit_Plan_Ammendment_of_the_IDP_Document_the_walkthrough_performed',
            'Audit_Plan_Ammendment_of_the_IDP_Any_non_compliance',
            'Audit_Plan_Ammendment_of_the_IDP_specify_if_yes_if_yes',
            'Audit_Plan_Ammendment_of_the_IDP_comments',

            'Audit_Plan_Drafting_the_annual_budget_Computerised_System',
            'Audit_Plan_Drafting_the_annual_budget_Document_the_process',
            'Audit_Plan_Drafting_the_annual_budget_Document_the_walkthrough_performed',
            'Audit_Plan_Drafting_the_annual_budget_Any_non_compliance',
            'Audit_Plan_Drafting_the_annual_budget_specify_if_yes_if_yes',
            'Audit_Plan_Drafting_the_annual_budget_comments',

            'Audit_Plan_Approval_of_the_annual_budget_Computerised_System',
            'Audit_Plan_Approval_of_the_annual_budget_Document_the_process',
            'Audit_Plan_Approval_of_the_annual_budget_Document_the_walkthrough_performed',
            'Audit_Plan_Approval_of_the_annual_budget_Any_non_compliance',
            'Audit_Plan_Approval_of_the_annual_budget_specify_if_yes_if_yes',
            'Audit_Plan_Approval_of_the_annual_budget_comments',

            'Audit_Plan_Publication_of_the_annual_budget_Computerised_System',
            'Audit_Plan_Publication_of_the_annual_budget_Document_the_process',
            'Audit_Plan_Publication_of_the_annual_budget_Document_the_walkthrough_performed',
            'Audit_Plan_Publication_of_the_annual_budget_Any_non_compliance',
            'Audit_Plan_Publication_of_the_annual_budget_specify_if_yes_if_yes',
            'Audit_Plan_Publication_of_the_annual_budget_comments',

            'Audit_Plan_Development_and_approval_of_the_SDBIP_Computerised_System',
            'Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_process',
            'Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_walkthrough_performed',
            'Audit_Plan_Development_and_approval_of_the_SDBIP_Any_non_compliance',
            'Audit_Plan_Development_and_approval_of_the_SDBIP_specify_if_yes_if_yes',
            'Audit_Plan_Development_and_approval_of_the_SDBIP_comments',

            'Audit_Plan_Revision_of_the_SDBIP_Computerised_System',
            'Audit_Plan_Revision_of_the_SDBIP_Document_the_process',
            'Audit_Plan_Revision_of_the_SDBIP_Document_the_walkthrough_performed',
            'Audit_Plan_Revision_of_the_SDBIP_Any_non_compliance',
            'Audit_Plan_Revision_of_the_SDBIP_specify_if_yes_if_yes',
            'Audit_Plan_Revision_of_the_SDBIP_comments',

            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Computerised_System',
            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_process',
            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_walkthrough_performed',
            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Any_non_compliance',
            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_specify_if_yes_if_yes',
            'Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_comments',

            'Audit_Plan_Budget_Implementation_and_monitoring_Computerised_System',
            'Audit_Plan_Budget_Implementation_and_monitoring_Document_the_process',
            'Audit_Plan_Budget_Implementation_and_monitoring_Document_the_walkthrough_performed',
            'Audit_Plan_Budget_Implementation_and_monitoring_Any_non_compliance',
            'Audit_Plan_Budget_Implementation_and_monitoring_specify_if_yes_if_yes',
            'Audit_Plan_Budget_Implementation_and_monitoring_comments',

            'Audit_Plan_Reporting_on_budget_implementation_Computerised_System',
            'Audit_Plan_Reporting_on_budget_implementation_Document_the_process',
            'Audit_Plan_RReporting_on_budget_implementation_Document_the_walkthrough_performed',  # ✅ fixed
            'Audit_Plan_RReporting_on_budget_implementation_Any_non_compliance',  # ✅ fixed
            'Audit_Plan_Reporting_on_budget_implementation_specify_if_yes_if_yes',
            'Audit_Plan_Reporting_on_budget_implementation_comments',

            'Audit_Plan_Annual_Planning_Computerised_System',
            'Audit_Plan_Annual_Planning_Document_the_process',
            'Audit_Plan_Annual_Planning_Document_the_walkthrough_performed',
            'Audit_Plan_Annual_Planning_Any_non_compliance',
            'Audit_Plan_Annual_Planning_specify_if_yes_if_yes',
            'Audit_Plan_Annual_Planning_comments',

            'Audit_Plan_Annual_budgets_Computerised_System',
            'Audit_Plan_Annual_budgets_Document_the_process',
            'Audit_Plan_Annual_budgets_Document_the_walkthrough_performed',
            'Audit_Plan_Annual_budgets_Any_non_compliance',
            'Audit_Plan_Annual_budgets_specify_if_yes_if_yes',
            'Audit_Plan_Annual_budgets_comments',
        ],
        "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning": [
            'Audit_Plan_IDP_Planning_Process_Computerised_System',
            'Audit_Plan_IDP_Planning_Process_Document_the_process',
            'Audit_Plan_IDP_Planning_Process_Document_the_walkthrough_performed',
            'Audit_Plan_IDP_Planning_Process_Any_non_compliance',
            'Audit_Plan_IDP_Planning_Process_specify_if_yes_if_yes',
            'Audit_Plan_IDP_Planning_Process_comments',

            'Audit_Plan_Drafting_the_IDP_Computerised_System',
            'Audit_Plan_Drafting_the_IDP_Document_the_process',
            'Audit_Plan_Drafting_the_IDP_Document_the_walkthrough_performed',
            'Audit_Plan_Drafting_the_IDP_Any_non_compliance',
            'Audit_Plan_Drafting_the_IDP_specify_if_yes_if_yes',
            'Audit_Plan_Drafting_the_IDP_comments',

            'Audit_Plan_Adoption_of_the_IDP_Computerised_System',
            'Audit_Plan_Adoption_of_the_IDP_Document_the_process',
            'Audit_Plan_Adoption_of_the_IDP_Document_the_walkthrough_performed',
            'Audit_Plan_Adoption_of_the_IDP_Any_non_compliance',
            'Audit_Plan_Adoption_of_the_IDP_specify_if_yes_if_yes',
            'Audit_Plan_Adoption_of_the_IDP_comments',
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
            for col_name, value in zip(columns, row or []):
                if value is None or str(value).strip() == '':
                    print(f"[DEBUG] Missing in {table}: {col_name} = {value}")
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
        flash("✅ All Strategic Planning & Budgeting Munis sections completed. Status updated to 'Performed'.", "success")
    else:
        table_label = incomplete_table.replace("Audit_Planning_Business_", "").replace("_", " ").title()
        flash(f"⚠️ Incomplete fields found in: '{table_label}'. Please complete all required inputs before marking as 'Performed'.", "warning")

    conn.commit()
    cursor.close()
    conn.close()








