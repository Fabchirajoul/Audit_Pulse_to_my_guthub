from db_utils import get_db_connection
from flask import session
from collections import defaultdict

def fetch_all_audit_submissions_by_audit_managers():
    from collections import defaultdict
    from db_utils import get_db_connection
    from flask import session

    table_map = {
        # 1.
        "committee meeting minutes": "Audit_Planning_Committee_Meeting_Minutes",
        # 2.
        "strategic documents": "Audit_Planning_Strategic_Documents",
        # 3.
        "audit team": "Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team",
        # 4.
        "engagement letters": "Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters",
        # 5.
        "minutes of meetings": "Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings",
        # 6.
        "fraud reports and whistle blowing": "Audit_Planning_Fraud_Reports_and_Whistle_Blowing",
        # 7.
        "overall understanding of the municipality and its environment": "Audit_Planning_Overall_Understanding_of_the_Municipality_and_ItS_Environment",
        # 8.
        "policies": "Audit_Planning_Policies",
        # 9.
        "prior year annual financial statements": "Audit_Planning_Prior_Year_Annual_Financial_Statements",
        # 10.
        "risk assessment per assertion": "Audit_Planning_Risk_Assessment_and_Response_assertion",
        # 11.
        "detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan",
        # 12.
        "evaluation of internal controls": "Audit_Planning_Risk_Assessment_and_Response_Evaluation",
        # 13.
        "revised risk assessment": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        # 14.
        "risk assessment (risk register)": "Audit_Planning_Risk_Assessment_Risk_Register",
        # 15.
        "annual internal audit plan": "Audit_Planning_Annual_Internal_Audit_Plan",
        # 16.
        "audit action plan (upload)": "Audit_Planning_Audit_Action_Plan_Upload",
        # 17.
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        
        # 18.
        "cash and cash equivalents":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence",
        "investments":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments",
        "short term deposits":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
        
        # 19.
        "capital test":"Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
        "correction test errors":"Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors",
        "assets inventory":"Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory",
        
        # 20.
        "consequences management":"Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management",
        
        # 18 .
        # "Payroll compensation of employees and employee benefit - MFMA":"",
        
        # 18.
        "perf mgmt monitoring reporting ":"Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring",
      
        
        # 19.
        "payments":"Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment",
        "services":"Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services",
        
        # 20.
        "receipts":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts",
        "receivables":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables",
        "revenue exchange":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange",
        "revenue non exchange":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange",
        
        # 21.
        "scm policy":"Audit_Planning_Business_Process_SCM_system_SCM_policy_MFMA",
        "scm system":"Audit_Planning_Business_Process_SCM_system_SCM_system",
        
        # 22.
        # "Strategic planning and budgeting_Munis":"",
        
        # 23.
        # "Understanding the entitys internal control relevant to the audit":"",
        
        # 24.
        # "":"",
        
        # 25.
    }

    email = session.get('email')
    results = defaultdict(list)

    if not email:
        return results

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Step 1: Get audit plans and due dates managed by this user
        cursor.execute("""
            SELECT Audit_Plan_Name, Audit_Plan_Due_date 
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE Audit_Plan_Audit_Managers LIKE ?
            ORDER BY Audit_Plan_Due_date DESC
        """, (f"%{email}%",))
        audit_plan_rows = cursor.fetchall()

        sorted_plans = sorted(audit_plan_rows, key=lambda row: row[1], reverse=True)
        if not sorted_plans:
            return results

        # Step 2: Loop through sorted plans and fetch matching data
        for subcat, table in table_map.items():
            for plan_name, due_date in sorted_plans:
                try:
                    cursor.execute(f"""
                        SELECT Audit_Plan_Name, Audit_Plan_Category, Audit_Plan_Sub_Category, Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager
                        FROM [AuditPlanningDatabase].[dbo].[{table}]
                        WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                    """, (plan_name,))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()

                    for row in rows:
                        record = dict(zip(columns, row))
                        print(f"[DEBUG] Subcat: {subcat} | Row: {record}")

                        results[subcat].append({
                            "Audit_Plan_Name": record.get("Audit_Plan_Name"),
                            "Audit_Plan_Category": record.get("Audit_Plan_Category") or "Unknown",
                            "sub_category": record.get("Audit_Plan_Sub_Category") or "Unknown",
                            "main_category": record.get("Audit_Plan_Category") or "Unknown",
                            "Audit_Plan_Due_date": due_date,
                            "sent_to_manager": record.get("Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager", "No") or "No"
                        })

                except Exception as table_error:
                    print(f"[WARNING] Table '{table}' query failed:", table_error)

    except Exception as e:
        print("[ERROR] While fetching audit submissions:", str(e))

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return results






def fetch_main_and_sub_categories(audit_plan_name):
    table_map = {
        "committee meeting minutes": "Audit_Planning_Committee_Meeting_Minutes",
        "strategic documents": "Audit_Planning_Strategic_Documents",
        "audit team": "Audit_Planning_Component_Audit_Planning_and_Communication_Audit_Team",
        "engagement letters": "Audit_Planning_Component_Audit_Planning_and_Communication_Engagement_Letters",
        "minutes of meetings": "Audit_Planning_Component_Audit_Planning_and_Communication_Minutes_of_Meetings",
        "fraud reports and whistle blowing": "Audit_Planning_Fraud_Reports_and_Whistle_Blowing",
        "overall understanding of the municipality and its environment": "Audit_Planning_Overall_Understanding_of_the_Municipality_and_ItS_Environment",
        "policies": "Audit_Planning_Policies",
        "prior year annual financial statements": "Audit_Planning_Prior_Year_Annual_Financial_Statements",
        "risk assessment per assertion": "Audit_Planning_Risk_Assessment_and_Response_assertion",
        "detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Detailed_audit_plan",
        "evaluation of internal controls": "Audit_Planning_Risk_Assessment_and_Response_Evaluation",
        "revised risk assessment": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        "risk assessment (risk register)": "Audit_Planning_Risk_Assessment_Risk_Register",
        "annual internal audit plan": "Audit_Planning_Annual_Internal_Audit_Plan",
        "audit action plan (upload)": "Audit_Planning_Audit_Action_Plan_Upload",
        "revised risk assessment and detailed audit plan": "Audit_Planning_Risk_Assessment_and_Response_Revised_risk_assessment",
        
        
        # 18.
        "cash and cash equivalents":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence",
        "investments":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments",
        "short term deposits":"Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
        
        # 19.
        "capital test":"Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
        "correction test errors":"Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors",
        "assets inventory":"Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory",
        
        # 20.
        "consequences management":"Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management",
        
        # 18 .
        # "Payroll compensation of employees and employee benefit - MFMA":"",
        
        # 18.
        "perf mgmt monitoring reporting ":"Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring",
      
        
        # 19.
        "payments":"Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment",
        "services":"Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services",
        
        # 20.
        "receipts":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts",
        "receivables":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables",
        "revenue exchange":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange",
        "revenue non exchange":"Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange",
        
        # 21.
        "scm policy":"Audit_Planning_Business_Process_SCM_system_SCM_policy_MFMA",
        "scm system":"Audit_Planning_Business_Process_SCM_system_SCM_system",
        
        # 22.
        "strategic planning":"Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning",
        "annual planning and budgeting":"Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting",
    }

    submissions_by_main = defaultdict(list)
    senior_names = []
    junior_names = []
    audit_manager_names = []
    seen_subs = set()

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1. Fetch emails
        cursor.execute("""
            SELECT [Audit_Plan_Risk_Senior_Managers], [Audit_Plan_Risk_Junior-Managers], [Audit_Plan_Audit_Managers]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
            WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
        """, (audit_plan_name,))
        plan_row = cursor.fetchone()

        if plan_row:
            senior_emails = [e.strip() for e in (plan_row[0] or "").split("||") if e.strip()]
            junior_emails = [e.strip() for e in (plan_row[1] or "").split("||") if e.strip()]
            manager_emails = [e.strip() for e in (plan_row[2] or "").split("||") if e.strip()]

            if senior_emails:
                cursor.execute(f"""
                    SELECT FullNames FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
                    WHERE email IN ({','.join(['?'] * len(senior_emails))})
                """, senior_emails)
                senior_names = [row[0] for row in cursor.fetchall()]

            if junior_emails:
                cursor.execute(f"""
                    SELECT FullNames FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
                    WHERE email IN ({','.join(['?'] * len(junior_emails))})
                """, junior_emails)
                junior_names = [row[0] for row in cursor.fetchall()]

            if manager_emails:
                cursor.execute(f"""
                    SELECT FullNames FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
                    WHERE email IN ({','.join(['?'] * len(manager_emails))})
                """, manager_emails)
                audit_manager_names = [row[0] for row in cursor.fetchall()]

        # 2. Distinct sub-categories (modified to include 'sent_to_manager')
        for main_cat, table in table_map.items():
            try:
                cursor.execute(f"""
                    SELECT Audit_Plan_Category, Audit_Plan_Sub_Category, Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager
                    FROM [AuditPlanningDatabase].[dbo].[{table}]
                    WHERE LTRIM(RTRIM(Audit_Plan_Name)) = ?
                """, (audit_plan_name,))
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()

                for row in rows:
                    record = dict(zip(columns, row))
                    key = (record.get("Audit_Plan_Category"), record.get("Audit_Plan_Sub_Category"))
                    if key not in seen_subs:
                        submissions_by_main[record.get("Audit_Plan_Category")].append({
                            "main_category": record.get("Audit_Plan_Category"),
                            "sub_category": record.get("Audit_Plan_Sub_Category"),
                            "audit_plan_name": audit_plan_name,
                            "sent_to_manager": record.get("Audit_Plan_Sub_Category_Reviewed_by_Audit_Manager", "No") or "No"
                        })
                        seen_subs.add(key)
            except Exception as err:
                print(f"[WARNING] Failed fetching from {table}: {err}")

    except Exception as e:
        print("[ERROR] Failed to fetch data:", e)

    finally:
        if cursor: cursor.close()
        if conn: conn.close()

    return {
        "submissions_by_main": dict(submissions_by_main),
        "senior_auditors": senior_names,
        "junior_auditors": junior_names,
        "audit_manager": audit_manager_names
    }


