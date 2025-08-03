from db_utils import get_db_connection
from datetime import datetime

def fetch_all_cash_and_cash_equivalence_sub_categories(audit_plan_name):
    """
    Fetch records from the three tables under the Cash and Cash Equivalence category
    and return them grouped by sub-category.
    """
    tables = {
        "Cash and Equivalence": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_Cash_and_Cash_Equivalence",
        "Short Term Deposits": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_short_term_deposits",
        "Investments": "Audit_Planning_Business_Process__Cash_and_Cash_Equivalence_investments"
    }

    grouped_results = {}
    conn = get_db_connection()
    cursor = conn.cursor()

    for label, table_name in tables.items():
        try:
            cursor.execute(f"""
                SELECT *
                FROM [AuditPlanningDatabase].[dbo].[{table_name}]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            columns = [desc[0] for desc in cursor.description]
            records = [dict(zip(columns, row)) for row in cursor.fetchall()]
            grouped_results[label] = records
        except Exception as e:
            print(f"❌ Error fetching from {table_name}: {e}")
            grouped_results[label] = []

    cursor.close()
    conn.close()
    return grouped_results



# 2 Inventory and capital assets
def fetch_all_inventory_and_capital_assets_sub_categories(audit_plan_name):
    """
    Fetch records from the three tables under the Cash and Cash Equivalence category
    and return them grouped by sub-category.
    """
    tables = {
        "Capital Test": "Audit_Planning_Business_Process_Inventory_and_capital_assets_capital_test",
        "Correction Test Errors": "Audit_Planning_Business_Process_Inventory_and_capital_assets_correction_test_errors",
        "Inventory": "Audit_Planning_Business_Process_Inventory_and_capital_assets_inventory"
    }

    grouped_results = {}
    conn = get_db_connection()
    cursor = conn.cursor()

    for label, table_name in tables.items():
        try:
            cursor.execute(f"""
                SELECT *
                FROM [AuditPlanningDatabase].[dbo].[{table_name}]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            columns = [desc[0] for desc in cursor.description]
            records = [dict(zip(columns, row)) for row in cursor.fetchall()]
            grouped_results[label] = records
        except Exception as e:
            print(f"❌ Error fetching from {table_name}: {e}")
            grouped_results[label] = []

    cursor.close()
    conn.close()
    return grouped_results


# 3 MFMA Consequence management
def fetch_all_mfma_consequences_management_sub_categories(audit_plan_name):
    """
    Fetch records from the MFMA Consequence Management table
    and return them grouped by each process step A–H,
    including general metadata like auditee and period-end info.
    """
    table_name = "Audit_Planning_Business_Process_MFMA_Consequence_management_consequences_management"
    grouped_results = {
        "A": [], "B": [], "C": [], "D": [],
        "E": [], "F": [], "G": [], "H": [],
        "meta": {}  # General audit info like Auditee, Period-End, Date, etc.
    }

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"""
            SELECT *
            FROM [AuditPlanningDatabase].[dbo].[{table_name}]
            WHERE [Audit_Plan_Name] = ?
        """, (audit_plan_name,))
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        for row in rows:
            record = dict(zip(columns, row))

            # Capture general metadata once from the first row
            if not grouped_results["meta"]:
                grouped_results["meta"] = {
                    "Audit_Plan_Auditee": record.get("Audit_Plan_Auditee", ""),
                    "Audit_Plan_Period_End": record.get("Audit_Plan_Period_End", ""),
                    "Audit_Plan_date": record.get("Audit_Plan_date", ""),
                    "Audit_Plan_WP_Reference": record.get("Audit_Plan_WP_Reference", "")
                }

            # Populate process step A-H data
            grouped_results["A"].append({
                "Document_the_process": record.get("Audit_Plan_Compliance_management_system_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Compliance_management_system_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Compliance_management_system_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Compliance_management_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Compliance_management_system_comments")
            })
            grouped_results["B"].append({
                "Document_the_process": record.get("Audit_Plan_Structures_for_consequence_management_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Structures_for_consequence_management_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Structures_for_consequence_management_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Structures_for_consequence_management_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Structures_for_consequence_management_comments")
            })
            grouped_results["C"].append({
                "Document_the_process": record.get("Audit_Plan_Reporting_of_Allegations_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Reporting_of_Allegations_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Reporting_of_Allegations_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Reporting_of_Allegations_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Reporting_of_Allegations_comments")
            })
            grouped_results["D"].append({
                "Document_the_process": record.get("Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Process_for_dealing_with_Unauthorised_Expenditure_comments")
            })
            grouped_results["E"].append({
                "Document_the_process": record.get("Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Process_for_dealing_with_Irregular_Expenditure_comments")
            })
            grouped_results["F"].append({
                "Document_the_process": record.get("Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Process_for_dealing_with_Fruitless_and_Wasteful_Expenditure_comments")
            })
            grouped_results["G"].append({
                "Document_the_process": record.get("Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Investigation_of_allegations_of_financial_misconduct_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Investigation_of_allegations_of_financial_misconduct_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Investigation_of_allegations_of_financial_misconduct_comments")
            })
            grouped_results["H"].append({
                "Document_the_process": record.get("Audit_Plan_Prior_year_audit_findings_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Prior_year_audit_findings_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Prior_year_audit_findings_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Prior_year_audit_findings_specify_if_yes"),
                "Comments": record.get("Audit_Plan_Prior_year_audit_findings_comments")
            })

    except Exception as e:
        print(f"❌ Error fetching from {table_name}: {e}")

    finally:
        cursor.close()
        conn.close()

    return grouped_results


# 5 Perf mgmt monitoring reporting - MFMA

def fetch_all_perf_management_monitoring_reporting_mfma_sub_categories(audit_plan_name):
    """
    Fetch records from the Performance Monitoring MFMA table
    and return them grouped by each process step A–D with 7 fields each,
    including audit-level metadata.
    """
    table_name = "Audit_Planning_Business_Process_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring"
    grouped_results = {
        "A": [], "B": [], "C": [], "D": [],
        "meta": {}
    }

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"""
            SELECT *
            FROM [AuditPlanningDatabase].[dbo].[{table_name}]
            WHERE [Audit_Plan_Name] = ?
        """, (audit_plan_name,))
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        for row in rows:
            record = dict(zip(columns, row))

            if not grouped_results["meta"]:
                grouped_results["meta"] = {
                    "Audit_Plan_Auditee": record.get("Audit_Plan_Auditee", ""),
                    "Audit_Plan_Period_End": record.get("Audit_Plan_Period_End", ""),
                    "Audit_Plan_date": record.get("Audit_Plan_date", ""),
                    "Audit_Plan_WP_Reference": record.get("Audit_Plan_WP_Reference", "")
                }

            # A. Establish a Performance Management System
            grouped_results["A"].append({
                "Computerised_System": record.get("Audit_Plan_Establish_a_Performance_Management_System_Computerised_System"),
                "Document_the_process": record.get("Audit_Plan_Establish_a_Performance_Management_System_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Establish_a_Performance_Management_System_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Establish_a_Performance_Management_System_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Establish_a_Performance_Management_specify_if_yes"),
                "Hyperlink": record.get("Audit_Plan_Establish_a_Performance_Management_Hyperlink_to_non_compliance_WP"),
                "Comments": record.get("Audit_Plan_Establish_a_Performance_Management_System_comments")
            })

            # B. Establish General System
            grouped_results["B"].append({
                "Computerised_System": record.get("Audit_Plan_Establish_General_Computerised_System"),
                "Document_the_process": record.get("Audit_Plan_Establish_General_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Establish_General_System_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Establish_General_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Establish_General_Hspecify_if_yes"),
                "Hyperlink": record.get("Audit_Plan_Establish_General_Hyperlink_to_non_compliance_WP"),
                "Comments": record.get("Audit_Plan_Establish_General_comments")
            })

            # C. Performance Monitoring and In-Year Revision of Plans
            grouped_results["C"].append({
                "Computerised_System": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Computerised_System"),
                "Document_the_process": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_System_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hspecify_if_yes"),
                "Hyperlink": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_Hyperlink_to_non_compliance_WP"),
                "Comments": record.get("Audit_Plan_Establish_Performance_monitoring_and_in_year_revision_of_plans_comments")
            })

            # D. Annual Performance Review and Reporting
            grouped_results["D"].append({
                "Computerised_System": record.get("Audit_Plan_Annual_performance_review_and_reporting_Computerised_System"),
                "Document_the_process": record.get("Audit_Plan_Annual_performance_review_and_reporting_Document_the_process"),
                "Document_the_walkthrough_performed": record.get("Audit_Plan_Annual_performance_review_and_reporting_System_Document_the_walkthrough_performed"),
                "Any_non_compliance": record.get("Audit_Plan_Annual_performance_review_and_reporting_Any_non_compliance"),
                "Specify_if_yes": record.get("Audit_Plan_Annual_performance_review_and_reporting_specify_if_yes"),
                "Hyperlink": record.get("Audit_Plan_Annual_performance_review_and_reporting_Hyperlink_to_non_compliance_WP"),
                "Comments": record.get("Audit_Plan_Annual_performance_review_and_reporting_comments")
            })

    except Exception as e:
        print(f"❌ Error fetching from {table_name}: {e}")

    finally:
        cursor.close()
        conn.close()

    return grouped_results



# 6 Purchases payables and payments

def fetch_all_purchases_payables_and_payments_sub_categories(audit_plan_name):
    """
    Fetch records from both Purchase Services and Payables and Payments tables.
    Group them under:
    - grouped_results["Purchase Services"]["A"–"D"]
    - grouped_results["Payables and Payments"]["A"–"E"]
    - grouped_results["meta"]
    """
    grouped_results = {
        "Purchase Services": {"A": [], "B": [], "C": [], "D": []},
        "Payables and Payments": {"A": [], "B": [], "C": [], "D": [], "E": []},
        "meta": {}
    }

    table_mapping = {
        "Purchase Services": "Audit_Planning_Business_Process_Purchases_payables_and_payments_purchase_services",
        "Payables and Payments": "Audit_Planning_Business_Process_Purchases_payables_and_payments_payable_and_payment"
    }

    conn = get_db_connection()
    cursor = conn.cursor()

    for section_key, table in table_mapping.items():
        try:
            cursor.execute(f"""
                SELECT *
                FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()

            for row in rows:
                record = dict(zip(columns, row))

                if not grouped_results["meta"]:
                    # Convert date field to datetime object if it's a string
                    date_val = record.get("Audit_Plan_date")
                    if isinstance(date_val, str):
                        try:
                            date_val = datetime.strptime(date_val, "%Y-%m-%d")
                        except ValueError:
                            date_val = None

                    grouped_results["meta"] = {
                        "Audit_Plan_Auditee": record.get("Audit_Plan_Auditee", ""),
                        "Audit_Plan_Period_End": record.get("Audit_Plan_Period_End", ""),
                        "Audit_Plan_date": date_val,
                        "Audit_Plan_WP_Reference": record.get("Audit_Plan_WP_Reference", "")
                    }

                # Append all sub-sections for Purchase Services
                if section_key == "Purchase Services":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_Nature_of_services_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Nature_of_services_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Nature_of_services_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Nature_of_services_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Nature_of_services_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Nature_of_services_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Nature_of_services_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Need_for_procurement_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Need_for_procurement_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Need_for_procurement_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Need_for_procurement_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Need_for_procurement_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Need_for_procurement_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Need_for_procurement_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Ordering_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Ordering_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Ordering_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Ordering_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Ordering_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Ordering_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Ordering_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        "Computerised_System": record.get("Audit_Plan_Receiving_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Receiving_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Receiving_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Receiving_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Receiving_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Receiving_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Receiving_comments")
                    })

                # Append all sub-sections for Payables and Payments
                elif section_key == "Payables and Payments":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_Recording_of_payable_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Recording_of_payable_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Recording_of_payable_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Recording_of_payable_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Receiving_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Recording_of_payable_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Recording_of_payable_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Controls_over_EFT_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Controls_over_EFT_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Controls_over_EFT_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Controls_over_EFT_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Controls_over_EFT_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Controls_over_EFT_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Controls_over_EFT_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Making_the_EFT_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Making_the_EFT_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Making_the_EFT_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Making_the_EFT_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Making_the_EFT_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Making_the_EFT_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Making_the_EFT_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        "Computerised_System": record.get("Audit_Plan_Recording_of_Payments_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Recording_of_Payments_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Recording_of_Payments_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Recording_of_Payments_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Recording_of_Payments_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Recording_of_Payments_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Recording_of_Payments_comments")
                    })
                    grouped_results[section_key]["E"].append({
                        "Computerised_System": record.get("Audit_Plan_Income_tax_considerations_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Income_tax_considerations_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Income_tax_considerations_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Income_tax_considerations_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Income_tax_considerations_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Income_tax_considerations_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Income_tax_considerations_comments")
                    })

        except Exception as e:
            print(f"❌ Error fetching from {table}: {e}")

    cursor.close()
    conn.close()
    return grouped_results

# 7 Revenue receivables and receipts
def fetch_all_revenue_receivables_and_receipts_sub_categories(audit_plan_name):
    """
    Fetch records grouped under:
    - Revenue Non Exchange: A–D
    - Revenue Exchange: A–I
    - Receivables: A–D
    - Receipts: A–C
    """
    from datetime import datetime
    grouped_results = {
        "Revenue Non Exchange": {"A": [], "B": [], "C": [], "D": []},
        "Revenue Exchange": {"A": [], "B": [], "C": [], "D": [], "E": [], "F": [], "G": [], "H": [], "I": []},
        "Receivables": {"A": [], "B": [], "C": [], "D": []},
        "Receipts": {"A": [], "B": [], "C": []},
        "meta": {}
    }

    table_mapping = {
        "Revenue Non Exchange": "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_non_exchange",
        "Revenue Exchange": "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Revenue_exchange",
        "Receivables": "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receivables",
        "Receipts": "Audit_Planning_Business_Process_Revenue_receivables_and_receipts_Receipts"
    }

    conn = get_db_connection()
    cursor = conn.cursor()

    for section_key, table in table_mapping.items():
        try:
            cursor.execute(f"""
                SELECT * FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()

            for row in rows:
                record = dict(zip(columns, row))

                if not grouped_results["meta"]:
                    date_val = record.get("Audit_Plan_date")
                    if isinstance(date_val, str):
                        try:
                            date_val = datetime.strptime(date_val, "%Y-%m-%d")
                        except ValueError:
                            date_val = None
                    grouped_results["meta"] = {
                        "Audit_Plan_Auditee": record.get("Audit_Plan_Auditee", ""),
                        "Audit_Plan_Period_End": record.get("Audit_Plan_Period_End", ""),
                        "Audit_Plan_date": date_val,
                        "Audit_Plan_WP_Reference": record.get("Audit_Plan_WP_Reference", "")
                    }

                # Revenue Non Exchange A-D
                if section_key == "Revenue Non Exchange":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_Appropriated_funds_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Appropriated_funds_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Appropriated_funds_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Appropriated_funds_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Appropriated_funds_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Appropriated_funds_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_RAppropriated_funds_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Conditional_grants_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Conditional_grants_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Conditional_grants_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Conditional_grants_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Conditional_grants_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Conditional_grants_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Conditional_grants_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Own_non_exchange_revenue_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Own_non_exchange_revenue_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Own_non_exchange_revenue_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Own_non_exchange_revenue_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Own_non_exchange_revenue_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Own_non_exchange_revenue_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Own_non_exchange_revenue_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        "Computerised_System": record.get("Audit_Plan_Other_non_exchange_income_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Other_non_exchange_income_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Other_non_exchange_income_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Other_non_exchange_income_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Other_non_exchange_income_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Other_non_exchange_income_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Other_non_exchange_income_comments")
                    })

                # Revenue Exchange A–I
                elif section_key == "Revenue Exchange":
                    keys = "ABCD"
                    base_fields = [
                        "Revenue_management_system",
                        "Receiving_orders",
                        "Delivering_services",
                        "Invoicing"
                    ]
                    for idx, k in enumerate(keys):
                        prefix = base_fields[idx]
                        grouped_results[section_key][k].append({
                            "Computerised_System": record.get(f"Audit_Plan_{prefix}_Computerised_System"),
                            "Document_the_process": record.get(f"Audit_Plan_{prefix}_Document_the_process"),
                            "Document_the_walkthrough_performed": record.get(f"Audit_Plan_{prefix}_Document_the_walkthrough_performed"),
                            "Any_non_compliance": record.get(f"Audit_Plan_{prefix}_Any_non_compliance"),
                            "Specify_if_yes": record.get(f"Audit_Plan_{prefix}_specify_if_yes_if_yes"),
                            "Hyperlink": record.get(f"Audit_Plan_{prefix}_Hyperlink_to_non_compliance_WP"),
                            "Comments": record.get(f"Audit_Plan_{prefix}_comments")
                        })

                    grouped_results[section_key]["E"].append({
                        "Computerised_System": record.get("Audit_Plan_Municipalities_and_municipal_entities_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Municipalities_and_municipal_entities_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Municipalities_and_municipal_entities_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Municipalities_and_municipal_entities_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Municipalities_and_municipal_entities_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Municipalities_and_municipal_entities_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Municipalities_and_municipal_entities_comments")
                    })
                    grouped_results[section_key]["F"].append({
                        "Computerised_System": record.get("Audit_Plan_Frequency_of_invoicing_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Frequency_of_invoicing_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Frequency_of_invoicing_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Frequency_of_invoicing_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Frequency_of_invoicing_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Frequency_of_invoicing_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Frequency_of_invoicing_comments")
                    })
                    grouped_results[section_key]["G"].append({
                        "Computerised_System": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Receiving_orders_approval_to_sell_goods_comments")
                    })
                    grouped_results[section_key]["H"].append({
                        "Computerised_System": record.get("Audit_Plan_Delivering_goods_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Delivering_goods_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Delivering_goods_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Delivering_goods_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Delivering_goods_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Delivering_goods_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Delivering_goods_comments")
                    })
                    grouped_results[section_key]["I"].append({
                        "Computerised_System": record.get("Audit_Plan_I_Invoicing_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_I_Invoicing_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_I_Invoicing_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_I_Invoicing_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_I_Invoicing_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_I_Invoicing_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_I_Invoicing_comments")
                    })

                # Receivables A–D
                elif section_key == "Receivables":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_Revenue_management_system_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Revenue_management_system_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Revenue_management_system_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Revenue_management_system_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Revenue_management_system_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Revenue_management_system_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Revenue_management_system_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Receivables_master_data_control_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Receivables_master_data_control_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Receivables_master_data_control_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Receivables_master_data_control_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Receivables_master_data_control_system_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Receivables_master_data_control_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Receivables_master_data_control_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Recording_of_receivable_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Recording_of_receivable_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Recording_of_receivable_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Recording_of_receivable_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Recording_of_receivable_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Recording_of_receivable_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Recording_of_receivable_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        "Computerised_System": record.get("Audit_Plan_Managing_receivables_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Managing_receivables_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Managing_receivables_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Managing_receivables_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Managing_receivables_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Managing_receivables_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Managing_receivables_comments")
                    })

                # Receipts A–C
                elif section_key == "Receipts":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_Cash_receipts_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Cash_receipts_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Cash_receipts_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Cash_receipts_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Cash_receipts_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Cash_receipts_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Cash_receipts_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Electronic_payments_received_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Electronic_payments_received_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Electronic_payments_received_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Electronic_payments_received_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Electronic_payments_received_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Electronic_payments_received_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Electronic_payments_received_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Recording_of_receipts_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Recording_of_receipts_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Recording_of_receipts_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Recording_of_receipts_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Recording_of_receipts_Document_specify_if_yes_if_yes"),
                        "Hyperlink": record.get("Audit_Plan_Recording_of_receipts_Hyperlink_to_non_compliance_WP"),
                        "Comments": record.get("Audit_Plan_Recording_of_receipts_comments")
                    })

        except Exception as e:
            print(f"❌ Error fetching from {table}: {e}")

    cursor.close()
    conn.close()
    return grouped_results





# 8 SCM System



# 9 Strategic planning and budgeting_Munis
def fetch_all_strategic_planning_and_budgetting_Munis_sub_categories(audit_plan_name):
    from datetime import datetime
    grouped_results = {
        "Strategic_Planning": {"A": [], "B": [], "C": [], "D": []},
        "Annual_Planning_and_Budgeting": {letter: [] for letter in "ABCDEFGHIJKL"},
        "meta": {}
    }

    table_mapping = {
        "Strategic_Planning": "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_strategic_planning",
        "Annual_Planning_and_Budgeting": "Audit_Planning_Business_Strategic_planning_and_budgeting_Munis_annual_planning_an_budgetting"
    }

    conn = get_db_connection()
    cursor = conn.cursor()

    for section_key, table in table_mapping.items():
        try:
            cursor.execute(f"""
                SELECT * FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE [Audit_Plan_Name] = ?
            """, (audit_plan_name,))
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()

            for row in rows:
                record = dict(zip(columns, row))

                if not grouped_results["meta"]:
                    date_val = record.get("Audit_Plan_date")
                    if isinstance(date_val, str):
                        try:
                            date_val = datetime.strptime(date_val, "%Y-%m-%d")
                        except ValueError:
                            date_val = None
                    grouped_results["meta"] = {
                        "Audit_Plan_Auditee": record.get("Audit_Plan_Auditee", ""),
                        "Audit_Plan_Period_End": record.get("Audit_Plan_Period_End", ""),
                        "Audit_Plan_date": date_val,
                        "Audit_Plan_WP_Reference": record.get("Audit_Plan_WP_Reference", "")
                    }

                if section_key == "Strategic_Planning":
                    grouped_results[section_key]["A"].append({
                        "Computerised_System": record.get("Audit_Plan_IDP_Planning_Process_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_IDP_Planning_Process_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_IDP_Planning_Process_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_IDP_Planning_Process_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_IDP_Planning_Process_specify_if_yes_if_yes"),
                        "Comments": record.get("Audit_Plan_IDP_Planning_Process_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        "Computerised_System": record.get("Audit_Plan_Drafting_the_IDP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Drafting_the_IDP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Drafting_the_IDP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Drafting_the_IDP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Drafting_the_IDP_specify_if_yes_if_yes"),
                        "Comments": record.get("Audit_Plan_Drafting_the_IDP_comments")
                    })
                    grouped_results[section_key]["C"].append({
                        "Computerised_System": record.get("Audit_Plan_Adoption_of_the_IDP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Adoption_of_the_IDP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Adoption_of_the_IDP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Adoption_of_the_IDP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Adoption_of_the_IDP_specify_if_yes_if_yes"),
                        "Comments": record.get("Audit_Plan_Adoption_of_the_IDP_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        "Computerised_System": record.get("Audit_Plan_Approval_of_the_IDP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Approval_of_the_IDP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Approval_of_the_IDP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Approval_of_the_IDP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Approval_of_the_IDP_specify_if_yes_if_yes"),
                        "Comments": record.get("Audit_Plan_Approval_of_the_IDP_comments")
                    })

                elif section_key == "Annual_Planning_and_Budgeting":
                    grouped_results[section_key]["A"].append({
                        
                        "Computerised_System": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_specify_if_yes_if_yes"),
                        
                        "Comments": record.get("Audit_Plan_Implementation_of_the_IDP_Comment_comments")
                    })
                    grouped_results[section_key]["B"].append({
                        
                        "Computerised_System": record.get("Audit_Plan_Ammendment_of_the_IDP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Ammendment_of_the_IDP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Ammendment_of_the_IDP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Ammendment_of_the_IDP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Ammendment_of_the_IDP_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Ammendment_of_the_IDP_comments")
                    })
                    grouped_results[section_key]["C"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Drafting_the_annual_budget_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Drafting_the_annual_budget_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Drafting_the_annual_budget_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Drafting_the_annual_budget_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Drafting_the_annual_budget_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Drafting_the_annual_budget_comments")
                    })
                    grouped_results[section_key]["D"].append({
                        
                        "Computerised_System": record.get("Audit_Plan_Approval_of_the_annual_budget_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Approval_of_the_annual_budget_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Approval_of_the_annual_budget_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Approval_of_the_annual_budget_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Approval_of_the_annual_budget_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Approval_of_the_annual_budget_comments")
                    })
                    grouped_results[section_key]["E"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Publication_of_the_annual_budget_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Publication_of_the_annual_budget_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Publication_of_the_annual_budget_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Publication_of_the_annual_budget_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Publication_of_the_annual_budget_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Publication_of_the_annual_budget_comments")
                    })
                    grouped_results[section_key]["F"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Development_and_approval_of_the_SDBIP_comments")
                    })
                    grouped_results[section_key]["G"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Revision_of_the_SDBIP_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Revision_of_the_SDBIP_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Revision_of_the_SDBIP_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Revision_of_the_SDBIP_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Revision_of_the_SDBIP_specify_if_yes_if_yes"),
                     
                        "Comments": record.get("Audit_Plan_Revision_of_the_SDBIP_comments")
                    })
                    grouped_results[section_key]["H"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_specify_if_yes_if_yes"),
                      
                        "Comments": record.get("Audit_Plan_Drafting_and_revision_of_the_adjustment_budget_comments")
                    })
                    grouped_results[section_key]["I"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Budget_Implementation_and_monitoring_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Budget_Implementation_and_monitoring_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Budget_Implementation_and_monitoring_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Budget_Implementation_and_monitoring_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Budget_Implementation_and_monitoring_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Budget_Implementation_and_monitoring_comments")
                    })
                    grouped_results[section_key]["J"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Reporting_on_budget_implementation_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Reporting_on_budget_implementation_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_RReporting_on_budget_implementation_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_RReporting_on_budget_implementation_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Reporting_on_budget_implementation_specify_if_yes_if_yes"),
                      
                        "Comments": record.get("Audit_Plan_Reporting_on_budget_implementation_comments")
                    })
                    grouped_results[section_key]["K"].append({
                       
                        "Computerised_System": record.get("Audit_Plan_Annual_Planning_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Annual_Planning_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Annual_Planning_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Annual_Planning_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Annual_Planning_specify_if_yes_if_yes"),
                       
                        "Comments": record.get("Audit_Plan_Annual_Planning_comments")
                    })
                    grouped_results[section_key]["L"].append({
                     
                        "Computerised_System": record.get("Audit_Plan_Annual_budgets_Computerised_System"),
                        "Document_the_process": record.get("Audit_Plan_Annual_budgets_Document_the_process"),
                        "Document_the_walkthrough_performed": record.get("Audit_Plan_Annual_budgets_Document_the_walkthrough_performed"),
                        "Any_non_compliance": record.get("Audit_Plan_Annual_budgets_Any_non_compliance"),
                        "Specify_if_yes": record.get("Audit_Plan_Annual_budgets_specify_if_yes_if_yes"),
                      
                        "Comments": record.get("Audit_Plan_Annual_budgets_comments")
                    })

        except Exception as e:
            print(f"❌ Error fetching from {table}: {e}")

    cursor.close()
    conn.close()
    return grouped_results


