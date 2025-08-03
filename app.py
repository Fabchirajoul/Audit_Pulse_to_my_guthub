from FUNCTIONS.junior_manager import fetch_audit_plans_for_junior_manager
from FUNCTIONS.general_functions import fetch_active_junior_auditors
from FUNCTIONS.senior_manager import fetch_audit_plans_for_senior_manager
from FUNCTIONS.general_functions import fetch_active_senior_auditors
from FUNCTIONS.audit_manager import fetch_audits_assigned_to_email
from FUNCTIONS.cae_create_audit_plan import fetch_all_audit_plans
from FUNCTIONS.audit_manager import fetch_audit_by_id, update_audit_plan_submission
import base64
from flask import jsonify, request
from FUNCTIONS.cae_create_audit_plan import cae_create_new_audit_plan_and_Assign_to_Audit_managers
from FUNCTIONS.meeting_and_report import fetch_meeting_reports_by_type, insert_meeting_report
import io
from flask import send_file, Response
from FUNCTIONS.it_support_update_password import update_user_password
from FUNCTIONS.it_support_add_new_user import insert_new_user
from datetime import datetime
from FUNCTIONS.it_support_fetch_all_user import fetch_all_user_accounts
from FUNCTIONS.login_function import fetch_user_by_email
from flask import Flask, request, render_template, redirect, session, url_for, jsonify, flash
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib
import pyodbc
from FUNCTIONS.general_functions import fetch_user_profile
from FUNCTIONS.pagination import paginate_processes
from FUNCTIONS.announcement import fetch_all_announcements, fetch_announcement_stats, set_last_seen_announcement_id, get_last_seen_announcement_id, insert_announcement

from db_utils import get_db_connection  # Database connection string

matplotlib.use('Agg')  # Use a non-GUI backend

app = Flask(__name__)
app.secret_key = 'secret_key'


# home page landing
@app.route('/')
def index():
    return render_template('login.html')

# Logout


@app.route('/logout')
def logout():
    session.clear()  # Clear all session data
    flash("You have been successfully logged out.", "info")
    return redirect(url_for('index'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = fetch_user_by_email(email)

        if user:
            db_email, db_password, account_type, access_permission = user

            if db_password == password:
                session['email'] = db_email

                if account_type == "Chief Executive Officer":
                    return redirect(url_for('Chief_Executive_Officer_Dashboard'))
                elif account_type == "Audit Manager":
                    return redirect(url_for('Audit_Manager_Dashboard'))
                elif account_type == "Senior Auditor":
                    return redirect(url_for('Senior_Auditor_Dashboard'))
                elif account_type == "Junior Auditor":
                    return redirect(url_for('Junior_Auditor_Dashboard'))
                elif account_type == "IT Support":
                    return redirect(url_for('IT_Support_Dashboard'))
                else:
                    flash("Unknown account type. Contact admin.", "error")
            else:
                flash("Invalid password. Please try again.", "error")
        else:
            flash("No account found with that email.", "error")

    return render_template('login.html')


# IT Support Section


@app.route('/IT_Support_Dashboard')
def IT_Support_Dashboard():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    page = int(request.args.get("page", 1))  # current page from URL
    per_page = 9

    # Fetch announcement stats
    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)

    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)

    unread_count = max(0, latest_id - last_seen_id)

    user_list = fetch_all_user_accounts()

    paginated_processes, total_pages, current_page = paginate_processes(
        user_list, page, per_page)

    return render_template('ITSupport.html',
                           user_list=paginated_processes,
                           user_profile=user_profile,
                           total_pages=total_pages,
                           current_page=current_page,
                           unread_announcement_count=unread_count)


@app.route('/IT_Support_Dashboard_ad_new_user', methods=['GET', 'POST'])
def IT_Support_Dashboard_add_new_user():
    email = session.get('email')

    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)

    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)

    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        full_name = request.form.get('full_name')
        user_email = request.form.get('email')
        user_role = request.form.get('user_role')
        account_status = request.form.get('account_status')
        profile_picture = request.files.get('profile_picture')
        created_by = email
        created_at = datetime.now()

        insert_new_user(
            full_name=full_name,
            user_email=user_email,
            user_role=user_role,
            account_status=account_status,
            profile_picture=profile_picture,
            created_by=created_by,
            created_at=created_at

        )

        # ✅ Redirect to avoid resubmission
        return redirect(url_for('IT_Support_Dashboard_add_new_user'))

    return render_template('ITSupportAddUser.html',
                           user_profile=user_profile,
                           unread_announcement_count=unread_count)


# IT user management


@app.route('/IT_Support_Dashboard_user_Management', methods=['GET', 'POST'])
def IT_Support_Dashboard_User_Management():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)

    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        form_email = request.form.get('email')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        update_user_password(form_email, new_password, confirm_password)
        return redirect(url_for('IT_Support_Dashboard_User_Management'))

    # GET request — show user management page
    user_list = fetch_all_user_accounts()
    return render_template('ITSupportUserManagement.html',
                           user_list=user_list,
                           user_profile=user_profile,
                           unread_announcement_count=unread_count)


# Performance report
@app.route('/IT_Support_Dashboard_performance_report')
def IT_Support_Dashboard_performance_report():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)

    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'ITSupportPerformanceReport.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# IT support Announcement


@app.route('/IT_Support_Dashboard_Announcement')
def IT_Support_Dashboard_Announcement():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch current stats
    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']

    # ✅ Reset session tracker to mark all as seen
    set_last_seen_announcement_id(email, latest_id)

    page = int(request.args.get("page", 1))
    per_page = 5
    announcements = fetch_all_announcements(account_type)

    paginated_processes, total_pages, current_page = paginate_processes(
        announcements, page, per_page)

    return render_template('ITSupportAnnouncement.html',
                           user_profile=user_profile,
                           total_pages=total_pages,
                           current_page=current_page,
                           announcements=paginated_processes,
                           unread_announcement_count=0)


# End of IT Support and Begining of Chief Audit Executive

# CHief Executive Officer Section

from FUNCTIONS.cae_edit_audit_plan import fetch_audit_plan_details_by_name
from FUNCTIONS.cae_audit_plan_dashboard import generate_stacked_audit_dashboard_chart
@app.route('/Chief_Executive_Officer_Dashboard')
def Chief_Executive_Officer_Dashboard():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    audit_plans = fetch_all_audit_plans()
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))
    
    


    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    # Pagination
    unread_count = max(0, latest_id - last_seen_id)
    page = int(request.args.get("page", 1))
    per_page = 11
    paginated_processes, total_pages, current_page = paginate_processes(
        audit_plans, page, per_page)
    
    chart = generate_stacked_audit_dashboard_chart()

    return render_template(
        'ChiefAuditExecutive.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plans=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
        chart=chart
       
    )
    
    
# Chief Audit Executive view team updates approved by audit manager
from FUNCTIONS.cae_open_audit_plan import cae_view_audit_plan_updated
@app.route('/Chief_Executive_Officer_Dashboard_open_audit_updates_approved_by_Audit_Manager')
def Chief_Executive_Officer_Dashboard_view_updated_audit_plans_carried():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    audit_plan_name = request.args.get('audit_plan_name')
    if not audit_plan_name:
        flash("Audit Plan Name is required.", "danger")
        return redirect(url_for('Chief_Executive_Officer_Dashboard'))

    # ✅ Call function and unpack both values
    approved_submissions, metadata = cae_view_audit_plan_updated(audit_plan_name)

    return render_template(
        'ChiefAuditExecutiveViewAuditPlanUpdates.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plan_name=audit_plan_name,
        approved_submissions=approved_submissions,
        metadata=metadata  # ✅ Ensure this is passed
    )


 
 
@app.route('/Chief_Executive_Officer_Dashboard_open_audit_updates_approved_by_Audit_Manager_and_sign', methods=['GET', 'POST'])
def Chief_Executive_Officer_Dashboard_view_updated_audit_plans_carried_and_sign():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_plan_name = request.args.get('audit_plan_name')
    main_category = request.args.get('main_category')
    sub_category = request.args.get('sub_category')

    # 🔁 POST: Approve / Disapprove actions
    if request.method == 'POST':
        action = request.form.get('action')  # 'approve' or 'disapprove'

        result = update_review_status_for_audit(audit_plan_name, main_category, sub_category, action, request.form.get("verdict_comment"),email)

        if '[SUCCESS]' in result:
            sub_category_clean = sub_category.strip()
            if action == 'approve':
                flash(f"The sub-category '{sub_category_clean}' for the audit plan '{audit_plan_name}' has been reviewed successfully.", "success")
            elif action == 'disapprove':
                flash(f"The sub-category '{sub_category_clean}' for the audit plan '{audit_plan_name}' has been disapproved and the senior and junior auditors have been notified.", "warning")
        else:
            flash(result, 'danger')

        return redirect(url_for(
                        'Chief_Executive_Officer_Dashboard_view_updated_audit_plans_carried_and_sign',
                        audit_plan_name=audit_plan_name,
                        main_category=main_category,
                        sub_category=sub_category
                    ))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Dispatch table for sub-category handlers
    dispatch = {
        "Committee Meeting Minutes": fetch_committee_meeting_minutes_for_signing,
        "Strategic Documents": fetch_strategic_documents_for_signing,
        "Fraud Reports and Whistle Blowing": fetch_reports_and_whistle_blowing_for_signing,
        "Policies": fetch_policies_for_signing,
        "Prior Year Annual Financial Statements": fetch_prior_year_annual_financial_statements_for_signing,

        # Component Audit Planning and Communication
        "Audit Team": fetch_audit_team_for_signing,
        "Engagement Letters": fetch_engagement_letters_for_signing,
        "Minutes of Meetings": fetch_comppnent_audit_minutes_and_meeting_for_signing,

        # Risk-Based Audit Planning
        "Annual Internal Audit Plan": fetch_annual_internal_audit_for_signing,
        "Audit Action Plan (Upload)": fetch_audit_action_plan_upload_for_signing,
        "Overall Understanding of the Municipality and Its Environment": fetch_overal_understanding_for_municiplaity_environment_for_signing,
        "Risk Assessment (Risk Register)": fetch_risk_assessment_risk_register_for_signing,

        # Risk Assessment and Response (shared function)
        "Risk assessment per assertion": fetch_risk_assessment_and_resoinse_assession_for_signing,
        "Detailed audit plan": fetch_risk_assessment_and_resoinse_assession_for_signing,
        "Evaluation of internal controls": fetch_risk_assessment_and_resoinse_assession_for_signing,
        "Revised risk assessment and detailed audit plan": fetch_risk_assessment_and_resoinse_assession_for_signing,
    }

    accepted_main_categories = [
        "Minutes and Reports",
        "Component Audit Planning and Communication",
        "Risk-Based Audit Planning",
        "Risk Assessment and Response",
        "Business Processes"
    ]

    if main_category in accepted_main_categories and sub_category in dispatch:
        fetch_function = dispatch[sub_category]
        records = fetch_function(audit_plan_name, main_category, sub_category)
    else:
        records = []

    return render_template(
        'ChiefAuditExecutiveViewAuditPlanUpdatesandSign.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plan_name=audit_plan_name,
        main_category=main_category,
        sub_category=sub_category,
        records_to_sign=records
    )
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
       
    
    



# Minutes of the meeting

@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports')
def Chief_Executive_Officer_DashboardMinutesandReports():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'ChiefAuditExecutiveMinutesandReports.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,

    )





# Minutes of a meeting Committe minutes meeting
@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports_committe_minutes_meeting')
def Chief_Executive_Officer_DashboardMinutesandReports_committe_minutes_meeting():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    reports = fetch_meeting_reports_by_type("Committe Minutes Meeting")

    page = int(request.args.get("page", 1))
    per_page = 10

    paginated_processes, total_pages, current_page = paginate_processes(
        reports, page, per_page)

    return render_template(
        'ChiefAuditExecutiveMinutesandReportsCommitteeMinutesMeeting.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        reports=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )


# Minutes of a meeting Prior year Financial Statement
@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports_prior_financial_year_end_statement')
def Chief_Executive_Officer_DashboardMinutesandReports_prior_financial_year_end_statement():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    reports = fetch_meeting_reports_by_type("Prior Year Financial Statement")

    page = int(request.args.get("page", 1))
    per_page = 5

    paginated_processes, total_pages, current_page = paginate_processes(
        reports, page, per_page)

    return render_template(
        'ChiefAuditExecutiveMinutesandReportsPriorYearFinancialStatement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        reports=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )

# Minutes of a meeting fraud reports and whislt blowing


@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports_fraud_reports_and_whistle_blowing')
def Chief_Executive_Officer_DashboardMinutesandReports_fraud_reports_and_whistle_blowing():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    reports = fetch_meeting_reports_by_type("Fraud Reports and Whislt Blowing")

    page = int(request.args.get("page", 1))
    per_page = 5

    paginated_processes, total_pages, current_page = paginate_processes(
        reports, page, per_page)

    return render_template(
        'ChiefAuditExecutiveMinutesandReportsFraudReportsWhistleBlowing.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        reports=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )

# Minutes of a meeting strategic documents


@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports_strategic_documents')
def Chief_Executive_Officer_DashboardMinutesandReports_strategic_documents():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    reports = fetch_meeting_reports_by_type("Strategic Documents")

    page = int(request.args.get("page", 1))
    per_page = 5

    paginated_processes, total_pages, current_page = paginate_processes(
        reports, page, per_page)

    return render_template(
        'ChiefAuditExecutiveMinutesandReportsStrategicDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        reports=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )

# Minutes of a meeting Policies


@app.route('/Chief_Executive_Officer_Dashboard_minutes_and_reports_meeting_policies')
def Chief_Executive_Officer_DashboardMinutesandReports_meeting_policies():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    reports = fetch_meeting_reports_by_type("Meeting Policies")

    page = int(request.args.get("page", 1))
    per_page = 5

    paginated_processes, total_pages, current_page = paginate_processes(
        reports, page, per_page)

    return render_template(
        'ChiefAuditExecutiveMinutesandReportsPolicies.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        reports=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )


# View minutes of meeting document


@app.route('/view_minutes/<int:report_id>')
def view_minutes(report_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT sub_folder_template_document_upload, original_filename
            FROM Planning_Documents_SUb_folder_items
            WHERE id = ?
        """, (report_id,))
        result = cursor.fetchone()

        if result and result[0]:
            file_data = result[0]
            original_filename = result[1] or "document.pdf"

            # Infer MIME type based on file extension
            ext = original_filename.lower().rsplit('.', 1)[-1]
            mimetype = {
                'pdf': 'application/pdf',
                'csv': 'text/csv',
                'xls': 'application/vnd.ms-excel',
                'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            }.get(ext, 'application/octet-stream')

            return Response(file_data, mimetype=mimetype)

        return "No document found.", 404
    except Exception as e:
        import traceback
        return f"<pre>{traceback.format_exc()}</pre>", 500
    finally:
        if conn:
            conn.close()


#Overall Understanding
@app.route('/Chief_Executive_Officer_Dashboard_overall_understanding')
def Chief_Executive_Officer_DashboardOverallUnderstanding():
    email = session.get('email')
    user_profile = fetch_user_profile(email)

    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'ChiefAuditExecutiveOverallUnderstanding.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


# Annual Internal Audit Plan
@app.route('/Chief_Executive_Officer_Dashboard_Annual_Internal_Audit_Plan')
def Chief_Executive_Officer_DashboardAnnualInternalAuditPlan():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'ChiefAuditExecutiveAnnualInternalAuditPlan.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# Risk Register


@app.route('/Chief_Executive_Officer_Dashboard_Risk_Register')
def Chief_Executive_Officer_DashboardRiskRegister():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'ChiefAuditExecutiveRiskRegister.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


# Settings
@app.route('/Chief_Executive_Officer_Dashboard_Settings', methods=['GET', 'POST'])
def Chief_Executive_Officer_Dashboard_Settings():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        form_email = session.get('email')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        update_user_password(form_email, new_password, confirm_password)
        return redirect(url_for('Chief_Executive_Officer_Dashboard_Settings'))

    return render_template(
        'ChiefAuditExecutiveSettings.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


# Announcement
@app.route('/Chief_Executive_Officer_Dashboard_Announcement')
def Chief_Executive_Officer_Dashboard_Announcement():
    email = session.get('email')
    if not email:
        flash("Please log in.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']

    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Reset after viewing
    set_last_seen_announcement_id(email, latest_id)

    page = int(request.args.get("page", 1))
    per_page = 6
    announcements = fetch_all_announcements(account_type)

    paginated_processes, total_pages, current_page = paginate_processes(
        announcements, page, per_page)

    return render_template(
        'ChiefAuditExecutiveAnnouncement.html',
        user_profile=user_profile,
        announcements=paginated_processes,
        unread_announcement_count=0,
        total_pages=total_pages,
        current_page=current_page
    )


# Chief Audit Executive Create an announcement
@app.route('/Chief_Executive_Officer_Dashboard_create_announcement', methods=['GET', 'POST'])
def Chief_Executive_Officer_Dashboard_create_announcement():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        subject = request.form.get('announcement_subject')
        message = request.form.get('announcement_message')
        audience = request.form.get('user_role')

        if not all([subject, message, audience]):
            flash("All fields are required.", "danger")
        else:
            success = insert_announcement(email, subject, message, audience)
            if success:
                flash("Announcement posted successfully.", "success")
            else:
                flash("Failed to post announcement.", "danger")

        return redirect(url_for('Chief_Executive_Officer_Dashboard_create_announcement'))

    return render_template(
        'ChiefAuditExecutiveCreateAnnouncement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


# User management
@app.route('/Chief_Executive_Officer_Dashboard_user_Management')
def Chief_Executive_Officer_Dashboard_user_Management():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetching all user records
    page = int(request.args.get("page", 1))  # current page from URL
    per_page = 9
    user_list = fetch_all_user_accounts()
    paginated_processes, total_pages, current_page = paginate_processes(
        user_list, page, per_page)

    return render_template(
        'ChiefAuditExecutiveUserManagement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        user_list=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )


# Create new audit






@app.route('/Chief_Executive_Officer_Dashboard_create_new_audit', methods=['GET', 'POST'])
def Chief_Executive_Officer_Dashboard_create_new_audit():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Announcement section
    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    audit_pulse_departments = fetch_distinct_audit_pulse_departments()

    # Editing logic
    audit_plan_name = request.args.get('audit_plan_name')
    audit_plan_created = None
    selected_audit_managers = []

    if audit_plan_name:
        audit_plan_created = fetch_audit_plan_details_by_name(audit_plan_name)

        # Handle list or string formats
        if audit_plan_created:
            managers_raw = audit_plan_created.get("Audit_Plan_Audit_Managers", "")
            if isinstance(managers_raw, str):
                selected_audit_managers = [email.strip() for email in managers_raw.split("||")]
            elif isinstance(managers_raw, list):
                selected_audit_managers = managers_raw
            else:
                selected_audit_managers = []

    if request.method == 'POST':
        try:
            audit_plan_name = request.form.get('Audit_Plan_Name')
            audit_year = request.form.get('Audit_year')
            departments = request.form.getlist("Audit_Department[]")
            audit_department = " || ".join(departments)

            audit_due_date_str = request.form.get('Audit_Plan_Due_date')
            audit_due_date = datetime.strptime(audit_due_date_str, '%Y-%m-%d')

            categories = request.form.getlist("Audit_Plan_Category[]")
            audit_category = " || ".join(categories)

            scope_of_work = request.form.get('Audit_Plan_Scope_of_Work')
            audit_objectives = request.form.get('Audit_Plan_Objectives')
            audit_managers_str = request.form.get('audit_managers_string')

            message = cae_create_new_audit_plan_and_Assign_to_Audit_managers(
                audit_plan_name, audit_year, audit_department,
                audit_due_date, audit_category, scope_of_work,
                audit_objectives, audit_managers_str, email
            )

            if message == "duplicate":
                flash("An audit plan with this name already exists. Please use a different name.", "warning")
            elif message == "success":
                flash("Audit Plan created and assigned successfully to Audit Managers.", "success")
            else:
                flash("An error occurred while creating the audit plan.", "danger")

            return redirect(url_for('Chief_Executive_Officer_Dashboard_create_new_audit'))

        except Exception as e:
            flash(f"An unexpected error occurred: {str(e)}", "danger")
            return redirect(url_for('Chief_Executive_Officer_Dashboard_create_new_audit'))

    return render_template(
        'ChiefAuditExecutiveCreateNewAudit.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plan_created=audit_plan_created,
        selected_audit_managers=selected_audit_managers,
        audit_pulse_departments=audit_pulse_departments
    )






@app.route('/search_members')
def search_members():
    query = request.args.get('q', '').strip().lower()

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT FullNames, email, UserProfilePicture
            FROM Audit_Planning_Register
            WHERE account_type = 'Audit Manager'
              AND access_permission = 'Active'
              AND LOWER(FullNames) LIKE ?
        """, [f"%{query}%"])  # ✅ Correct placeholder for SQL Server / pyodbc

        results = cursor.fetchall()

        data = []
        for full_name, email, profile_pic in results:
            image = (
                f"data:image/jpeg;base64,{base64.b64encode(profile_pic).decode('utf-8')}"
                if profile_pic else None
            )
            data.append({
                'full_name': full_name,
                'email': email,
                'profile_picture': image
            })

        return jsonify(data)

    except Exception as e:
        print(f"Error during search: {e}")
        return jsonify([])

    finally:
        if conn:
            conn.close()

# CAE view uploaded documents
from FUNCTIONS.A_CAE_create_new_execution_plan import fetch_all_execution_plans_with_creator_name
@app.route('/ChiefAuditExecutive_Dashboard_view_all_uploaded_documents')
def ChiefAuditExecutive_Dashboard_view_all_uploaded_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    sub_folder = fetch_sub_folder_documents()
    sub_folder_counts = fetch_sub_folder_document_counts()

    grouped_documents = fetch_uploaded_documents_grouped_by_folder_and_template_paginated()
    

    return render_template(
        'ChiefAuditExecutiveViewPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        grouped_documents=grouped_documents,
        sub_folder=sub_folder,
        sub_folder_counts=sub_folder_counts,
        
    )
    
    
################################# CEA EXECUTION  #########################################
# CAE view execution
@app.route('/ChiefAuditExecutive_execution')
def ChiefAuditExecutive_execution():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    execution_plans = fetch_all_execution_plans_with_creator_name()
    

    return render_template(
        'ChiefAuditExecutiveExecution.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        execution_plans=execution_plans
        # sub_folder_counts=uploads
    )
    
# CEA create and assign execution plan
from FUNCTIONS.CAE_Fethc_all_Execution_main_folders import fetch_execution_main_folders
from FUNCTIONS.A_Fetch_Departments import fetch_distinct_audit_pulse_departments 
from FUNCTIONS.A_CAE_create_new_execution_plan import insert_execution_plan_if_not_exists
@app.route('/ChiefAuditExecutive_execution_create_execution_plan', methods=['GET', 'POST'])
def ChiefAuditExecutive_execution_create_execution_plan():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    execution_categories = fetch_execution_main_folders()
    audit_pulse_departments = fetch_distinct_audit_pulse_departments()

    if request.method == 'POST':
        insert_data = {
            'Execution_Plan_Name': request.form.get('Audit_Plan_Name').strip(),
            'Execution_Year': request.form.get('Audit_year'),
            'Execution_Due_Date': request.form.get('Audit_Plan_Due_date'),
            'Execution_Department': '||'.join(request.form.getlist('Audit_Department[]')),
            'Execution_Main_Folder': '||'.join(request.form.getlist('Audit_Plan_Category[]')),
            'Execution_Plan_Managers': request.form.get('audit_managers_string', '').strip(),
            'Execution_Plan_Scope': request.form.get('Audit_Plan_Scope_of_Work', '').strip(),
            'Execution_Plan_Objectives': request.form.get('Audit_Plan_Objectives', '').strip()
        }

        success = insert_execution_plan_if_not_exists(insert_data, email)

        if success:
            flash("Execution plan successfully created.", "success")
            return redirect(url_for('ChiefAuditExecutive_execution'))
        else:
            flash("An execution plan with this name already exists. You can edit this plan.", "warning")

    audit_plan_name = request.args.get('audit_plan_name')
    audit_plan_created = None
    selected_audit_managers = []

    if audit_plan_name:
        audit_plan_created = fetch_audit_plan_details_by_name(audit_plan_name)
        if audit_plan_created:
            managers_raw = audit_plan_created.get("Audit_Plan_Audit_Managers", "")
            if isinstance(managers_raw, str):
                selected_audit_managers = [email.strip() for email in managers_raw.split("||")]
            elif isinstance(managers_raw, list):
                selected_audit_managers = managers_raw

    return render_template(
        'ChiefAuditExecutiveExecutioncreateexecutionplan.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plan_created=audit_plan_created,
        selected_audit_managers=selected_audit_managers,
        execution_categories=execution_categories,
        audit_pulse_departments=audit_pulse_departments
    )








    
########################### CAE EXECUTION WILL END HERE #######################################################

############################ ---- AUDIT MANAGER EXECUTION SECTION ----- ########################################


from FUNCTIONS.AB_Audit_Manager_Fetch_Execution import fetch_execution_plans_assigned_to_audit_manager
@app.route('/Audit_Manager_Dashboard_execution')
def Audit_Manager_Dashboard_execution():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetch execution plans assigned to this Audit Manager
    assigned_audits = fetch_execution_plans_assigned_to_audit_manager(email)
    audit_pulse_departments = fetch_distinct_audit_pulse_departments()
    
    # print("These are the departments: ", audit_pulse_departments)

    # Pagination logic
    page = int(request.args.get("page", 1))
    per_page = 18
    paginated_processes, total_pages, current_page = paginate_processes(
        assigned_audits, page, per_page)

    return render_template(
        'AuditManagerExecutionDashboard.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        assigned_audits=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
        audit_pulse_departments=audit_pulse_departments
    )
    

# Audit Manager re-assign execution plan
from FUNCTIONS.AB_Audit_Manager_Fetch_Execution import fetch_execution_plan_by_id,  fetch_execution_subfolder_options, update_execution_plan_reassignment
@app.route('/Audit_Manager_Dashboard_view_and_re_assign_execution_Plan', methods=['GET', 'POST'])
def Audit_Manager_Dashboard_view_and_re_assign_execution_Plan():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    if not user_profile:
        flash("User profile not found. Please contact admin.", "danger")
        return redirect(url_for('login'))

    execution_id = request.args.get('execution_id')

    # Fetch categories early for GET and POST
    execution_record, sub_categories_by_category = fetch_execution_plan_by_id(execution_id) if execution_id else (None, {})

    senior_auditors = fetch_active_senior_auditors()
    junior_auditors = fetch_active_junior_auditors()

    # If form is submitted (POST), process update
    if request.method == 'POST':
        conn = get_db_connection()
        success = update_execution_plan_reassignment(conn, execution_id, request.form, sub_categories_by_category)
        conn.close()

        if success:
            flash("Execution plan successfully reassigned.", "success")
        else:
            flash("Failed to update execution plan.", "danger")

        return redirect(url_for('Audit_Manager_Dashboard_view_and_re_assign_execution_Plan', execution_id=execution_id))

    # Announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'AuditManagerExecutionDashboardViewAssignedExecutives.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        senior_auditors=senior_auditors,
        audit_record=execution_record,
        junior_auditors=junior_auditors,
        sub_categories_by_category=sub_categories_by_category
    )




# Helper endpoint
@app.route('/api/get_execution_subfolders', methods=['POST'])
def get_execution_subfolders():
    data = request.get_json()
    main_folder = data.get('main_folder')
    options = fetch_execution_subfolder_options(main_folder)
    return jsonify(options)















################################# AUDIT MANAGER ENDS HERE  ###################################################


################################# SENIOR AUDITOR EXECUTION STARTS HERE  #########################################
from FUNCTIONS.ABC_Senior_Auditor_Fetch_Execution import fetch_execution_plans_assigned_to_senior 
@app.route('/Senior_audit_Manager_Dashboard_execution')
def Senior_audit_Manager_Dashboard_execution():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetch execution plans assigned to this Audit Manager
    assigned_executions = fetch_execution_plans_assigned_to_senior(email)
    audit_pulse_departments = fetch_distinct_audit_pulse_departments()
    
    # print("These are the departments: ", audit_pulse_departments)

    # Pagination logic
    page = int(request.args.get("page", 1))
    per_page = 18
    paginated_processes, total_pages, current_page = paginate_processes(
        assigned_executions, page, per_page)

    return render_template(
        'SeniorAuditManagerExecution.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        assigned_executions=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
        audit_pulse_departments=audit_pulse_departments
    )
    

# Workflow for the senior audit manager execution
from FUNCTIONS.ABC_Senior_Auditor_Fetch_Execution import senior_audit_manager_fetch_execution_plan_by_id, fetch_execution_plan_carry_out_by_name

@app.route('/Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager')
def Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Get audit_id from query params
    audit_id = request.args.get("audit_id", type=int)
    if not audit_id:
        flash("Invalid audit ID.", "danger")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    # Fetch execution plan and aligned folders by ID
    execution_record, aligned_folders, carry_out_rows = senior_audit_manager_fetch_execution_plan_by_id(audit_id)
    if not execution_record:
        flash("No execution plan found for the provided ID.", "danger")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    audit_pulse_departments = fetch_distinct_audit_pulse_departments()

    return render_template(
        'SeniorAuditManagerExecutionAssignAuditTojunior.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        senior_manager_assigned_executions=execution_record,
        aligned_folders=aligned_folders,
        audit_id=audit_id,
        audit_pulse_departments=audit_pulse_departments
    )


# Senior audit manager start workflow for an assigned execution plan
@app.route('/Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager_and_carry_out')
def Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager_and_carry_out():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    audit_id = request.args.get("audit_id", type=int)
    if not audit_id:
        flash("Invalid audit ID.", "danger")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    execution_record, aligned_folders, carry_out_rows = senior_audit_manager_fetch_execution_plan_by_id(audit_id)
    if not execution_record:
        flash("No execution plan found for the provided ID.", "danger")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    # ✅ FIXED GROUPING: Main → Sub Folder 1 → Sub Folder 2 → Sub Folder 3
    grouped_folders = {}

    for record in carry_out_rows:
        main = record['Execution_Main_Folder']
        sub1 = record['Execution_SUb_Folder_1']
        sub2 = record['Execution_SUb_Folder_2']
        sub3 = record['Execution_SUb_Folder_3']
        status = record['Execution_Plan_Folder_Status']
        transferred = record['Execution_Plan_Folder_Send_to_audit_Manager']

        grouped_folders.setdefault(main, {}).setdefault(sub1, {}).setdefault(sub2, []).append({
            'sub3': sub3,
            'status': status,
            'transferred': transferred
        })

    audit_pulse_departments = fetch_distinct_audit_pulse_departments()

    return render_template(
        'SeniorAuditManagerExecutionAssignAuditTojuniorAndCarryOut.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        senior_manager_assigned_executions=execution_record,
        aligned_folders=aligned_folders,
        carry_out_grouped_folders=grouped_folders,
        audit_id=audit_id,
        audit_pulse_departments=audit_pulse_departments
    )

    


from FUNCTIONS.ABC_Senior_Auditor_Fetch_Execution import fetch_execution_carry_out_record, fetch_sub_folder_3_by_sub_folder_2, fetch_uploaded_execution_documents
@app.route('/Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager_and_carry_out_and_Upload')
def Senior_audit_Manager_Dashboard_execution_view_task_senior_audit_manager_and_carry_out_and_Upload():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch user data
    user_profile = fetch_user_profile(email)
    account_type = user_profile.get('account_type', '')
    stats = fetch_announcement_stats(account_type)
    latest_id = stats.get('latest_id', 0)
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Get parameters
    audit_id = request.args.get("audit_id", type=int)
    main = request.args.get("main")
    sub1 = request.args.get("sub1")
    sub2 = request.args.get("sub2")
    plan_name = request.args.get("plan_name")

    if not audit_id or not main or not sub1 or not plan_name:
        flash("Missing required parameters for workflow.", "danger")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    # Fetch current record
    selected_record = fetch_execution_carry_out_record(plan_name, main, sub1, sub2)

    if not selected_record:
        flash("No carry-out record found for this combination.", "warning")
        return redirect(url_for('Senior_audit_Manager_Dashboard_execution'))

    # Fetch all Sub Folder 3 based on Sub Folder 2
    sub_folder_2 = selected_record.get("Execution_SUb_Folder_2", "")
    sub_folder_3_options = fetch_sub_folder_3_by_sub_folder_2(plan_name, main, sub1, sub2)
    
    
    uploaded_documents = fetch_uploaded_execution_documents(plan_name, main, sub1, sub2)
    return render_template(
        'SeniorAuditManagerExecutionAssignAuditTojuniorAndCarryOutAndUpload.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        selected_record=selected_record,
        sub_folder_3_options=sub_folder_3_options,
        audit_id=audit_id,
        main_folder=main,
        sub_folder_1=sub1,
        plan_name=plan_name,
        uploaded_documents=uploaded_documents
    )



 # upload documents now
from FUNCTIONS.ABC_Senior_Auditor_Fetch_Execution import update_or_insert_execution_document
@app.route('/upload_execution_document_helper', methods=['POST'])
def upload_execution_document_helper():
    try:
        plan_name = request.form.get('Execution_Plan_Name')
        audit_id = request.form.get('audit_id')
        main = request.form.get('main')
        sub1 = request.form.get('sub1')
        sub2 = request.form.get('sub2')
        sub3 = request.form.get('sub_folder_3')
        file = request.files.get('file')

        if not all([plan_name, audit_id, main, sub1, sub2, sub3, file]):
            flash("Missing required parameters for workflow.", "danger")
            return redirect(request.referrer)

        file_data = file.read()

        success = update_or_insert_execution_document(plan_name, main, sub1, sub2, sub3, file_data)
        if success:
            flash("Document uploaded and status updated successfully.", "success")
        else:
            flash("An error occurred during document update.", "danger")

    except Exception as e:
        flash(f"Unexpected error: {str(e)}", "danger")

    return redirect(request.referrer)

    
    
@app.route('/preview_uploaded_document', methods=['POST'])
def preview_uploaded_document():
    doc_id = request.form.get("doc_id")
    if not doc_id:
        return "Missing document ID", 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT Execution_Plan_Uploaded_Document
            FROM [AuditPlanningDatabase].[dbo].[Execution_Create_New_Execution_plan_Carry_Out]
            WHERE id = ?
        """, (doc_id,))
        result = cursor.fetchone()
        if not result:
            return "File not found", 404

        file_data = result[0]
        return send_file(
            io.BytesIO(file_data),
            download_name="uploaded_document.pdf",  # Adjust as needed
            mimetype="application/pdf"
        )
    except Exception as e:
        return f"Error: {e}", 500





    
    
    








################################# SENIOR AUDITOR EXECUTION ENDS HERE  ############################################








################ CEA REPORTING WILL START HERE ###################################




# CEA create and assign reporting plan


    
    
    



################### CEA REPORTING WILL END HERE ################################################################


################## AUDIT MANAGER REPORTING STARTS HERE ##########################################################

    
    
# Audit manager view and re-asign report plans




################# AUDIT MANAGER REPORTING ENDS HERE ###########################################################


################# SENIOR AUDIT MANAGER REPORTING STARTS HERE ###########################################################

    
    
################# SENIOR AUDIT MANAGER REPORTING ENDS HERE ###########################################################


































# Audit Manager Section


@app.route('/Audit_Manager_Dashboard')
def Audit_Manager_Dashboard():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # All of this section for announcement
    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetch audits assigned to this user
    assigned_audits = fetch_audits_assigned_to_email(email)

# Pagination
    page = int(request.args.get("page", 1))  # current page from URL
    per_page = 18
    paginated_processes, total_pages, current_page = paginate_processes(
        assigned_audits, page, per_page)

    return render_template(
        'AuditManager.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        assigned_audits=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )

# Audit Manager view assigned task


@app.route('/Audit_Manager_Dashboard_view_assigned_task')
def Audit_Manager_Dashboard_view_assigned_task():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    audit_id = request.args.get('audit_id')
    
    audit_record = None
    sub_categories_by_category = {}
    
    if audit_id:
        audit_record, sub_categories_by_category = fetch_audit_by_id(audit_id)
    
    senior_auditors = fetch_active_senior_auditors()
    junior_auditors = fetch_active_junior_auditors()

    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    
    return render_template(
        'AuditManagerViewAssignedTask.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        senior_auditors=senior_auditors,
        audit_record=audit_record,
        junior_auditors=junior_auditors,
        enumerate=enumerate,
        sub_categories_by_category=sub_categories_by_category
    )


# Update assigned Audit plan


@app.route('/submit_audit_plan_update', methods=['POST'])
def submit_audit_plan_update():
    audit_plan_name = request.form.get('Audit_Plan_Name')
    due_date = request.form.get('Audit_Plan_Due_date')
    scope = request.form.get('Audit_Plan_Scope_of_Work')
    objectives = request.form.get('Audit_Plan_Objectives')

    audit_categories = request.form.getlist('Audit_Plan_Category[]')

    all_senior_assignments = []
    all_junior_assignments = []

    for cat_index, category in enumerate(audit_categories):
        sub_categories = request.form.getlist(f"sub_category_names_{cat_index}[]")

        for sub_index, sub_cat in enumerate(sub_categories):
            senior_key = f"senior_{sub_index}_{cat_index}[]"
            junior_key = f"junior_{sub_index}_{cat_index}[]"

            senior_emails = request.form.getlist(senior_key)
            junior_emails = request.form.getlist(junior_key)

            if senior_emails:
                joined_seniors = ",".join(senior_emails)
                all_senior_assignments.append(f"{category} || {joined_seniors} || {sub_cat}")

            if junior_emails:
                joined_juniors = ",".join(junior_emails)
                all_junior_assignments.append(f"{category} || {joined_juniors} || {sub_cat}")

    # Final formatted assignment strings
    senior_assignment_str = " || ".join(all_senior_assignments)
    junior_assignment_str = " || ".join(all_junior_assignments)

    success = update_audit_plan_submission(
        audit_plan_name=audit_plan_name,
        due_date=due_date,
        scope=scope,
        objectives=objectives,
        senior_manager_email="",  # Optional, left empty
        senior_assignment_str=senior_assignment_str,
        junior_assignment_str=junior_assignment_str
    )

    if success:
        flash("Audit plan updated successfully!", "success")
    else:
        flash("Failed to update audit plan.", "danger")

    return redirect(request.referrer)












# Review team Updates
from FUNCTIONS.audit_manager_receive_team_update import fetch_all_audit_submissions_by_audit_managers, fetch_main_and_sub_categories
@app.route('/Audit_Manager_Dashboard_review_team_updates')
def Audit_Manager_Dashboard_Review_team_updates():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch user profile
    user_profile = fetch_user_profile(email)

    # Announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetch team submissions (dict with subcategory keys)
    all_team_submissions = fetch_all_audit_submissions_by_audit_managers()

    # Flatten to a unique list of audit plans for pagination
    flat_submissions = []
    seen_names = set()
    for subcat, submissions in all_team_submissions.items():
        for item in submissions:
            name = item["Audit_Plan_Name"]
            if name not in seen_names:
                seen_names.add(name)
                flat_submissions.append(item)

    # Pagination
    page = int(request.args.get("page", 1))
    per_page = 18
    paginated_processes, total_pages, current_page = paginate_processes(
        flat_submissions, page, per_page
    )

    return render_template(
        'AuditManagerReviewTeamUpdates.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        total_pages=total_pages,
        current_page=current_page,
        all_team_submissions=paginated_processes  # flattened & paginated
    )


# Audit Manager 
from flask import request, session, flash, redirect, url_for, render_template
from collections import defaultdict

@app.route('/Audit_Manager_Dashboard_review_team_updates_per_audit_id')
def Audit_Manager_Dashboard_Review_team_updates_per_audit_id():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # ✅ Get audit plan name from query string
    audit_plan_name = request.args.get('audit_plan_name')
    if not audit_plan_name:
        flash("Missing audit plan name.", "danger")
        return redirect(url_for('Audit_Manager_Dashboard_Review_team_updates'))

    # ✅ NEW: Get main_category and sub_category from query string
    main_category = request.args.get('main_category')
    sub_category = request.args.get('sub_category')

    user_profile = fetch_user_profile(session.get('email'))

    # 👉 Modified to unpack extra values (senior & junior)
    category_data = fetch_main_and_sub_categories(audit_plan_name)
    categories = sum(category_data["submissions_by_main"].values(), [])  # flat list
    senior_auditors = category_data["senior_auditors"]
    junior_auditors = category_data["junior_auditors"]

    # Group the fetched categories by main category
    all_team_submissions_by_main = defaultdict(list)
    for row in categories:
        all_team_submissions_by_main[row["main_category"]].append(row)

    # Announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Pass all required values to the template
    return render_template(
        'AuditManagerReviewTeamUpdatesPerAudit.html',
        user_profile=user_profile,
        audit_plan_name=audit_plan_name,
        categories=categories,
        unread_announcement_count=unread_count,
        all_team_submissions_by_main=all_team_submissions_by_main,
        senior_auditors=senior_auditors,
        junior_auditors=junior_auditors,
        audit_manager_name=category_data["audit_manager"],
        main_category=main_category,         # ✅ added
        sub_category=sub_category            # ✅ added
    )


# Audit Manager review team update and sign
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import fetch_strategic_documents_for_signing
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import fetch_committee_meeting_minutes_for_signing
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import fetch_reports_and_whistle_blowing_for_signing
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import fetch_policies_for_signing
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import fetch_prior_year_annual_financial_statements_for_signing
from FUNCTIONS.Audit_Manager_Open_Audit_Plan import (
    fetch_strategic_documents_for_signing,
    fetch_committee_meeting_minutes_for_signing,
    fetch_reports_and_whistle_blowing_for_signing,
    fetch_policies_for_signing,
    fetch_prior_year_annual_financial_statements_for_signing,
    fetch_audit_team_for_signing,
    fetch_engagement_letters_for_signing,
    fetch_annual_internal_audit_for_signing,
    fetch_audit_action_plan_upload_for_signing,
    fetch_overal_understanding_for_municiplaity_environment_for_signing,
    fetch_risk_assessment_risk_register_for_signing,
    fetch_risk_assessment_and_resoinse_assession_for_signing,
    fetch_comppnent_audit_minutes_and_meeting_for_signing
    
)

from FUNCTIONS.Audit_Manager_open_Audit_Plan_and_Sign import update_review_status_for_audit  # adjust path if needed

from flask import render_template, session, redirect, request, flash, url_for
from FUNCTIONS.audit_manager_business_process import (fetch_all_cash_and_cash_equivalence_sub_categories,
                                                      fetch_all_inventory_and_capital_assets_sub_categories,
                                                      fetch_all_mfma_consequences_management_sub_categories,
                                                      fetch_all_perf_management_monitoring_reporting_mfma_sub_categories,
                                                      fetch_all_purchases_payables_and_payments_sub_categories,
                                                      fetch_all_revenue_receivables_and_receipts_sub_categories,
                                                      fetch_all_strategic_planning_and_budgetting_Munis_sub_categories
                                                      
                                                      
                                                      )

@app.route('/Audit_Manager_Dashboard_review_team_updates_per_audit_id_ReviewandSign', methods=['GET', 'POST'])
def Audit_Manager_Dashboard_Review_team_updates_per_audit_id_ReviewandSign():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_plan_name = request.args.get('audit_plan_name')
    main_category = request.args.get('main_category')
    sub_category = request.args.get('sub_category')

    if request.method == 'POST':
        action = request.form.get('action')  # 'approve' or 'disapprove'
        result = update_review_status_for_audit(audit_plan_name, main_category, sub_category, action, request.form.get("verdict_comment"), email)

        if '[SUCCESS]' in result:
            sub_category_clean = sub_category.strip()
            if action == 'approve':
                flash(f"The sub-category '{sub_category_clean}' for the audit plan '{audit_plan_name}' has been reviewed successfully.", "success")
            elif action == 'disapprove':
                flash(f"The sub-category '{sub_category_clean}' for the audit plan '{audit_plan_name}' has been disapproved and the senior and junior auditors have been notified.", "warning")
        else:
            flash(result, 'danger')

        return redirect(request.url)

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Default: empty grouped records
    records_grouped = {}

    if main_category == "Business Processes":
        if sub_category == "Cash and cash equivalents":
            records_grouped = fetch_all_cash_and_cash_equivalence_sub_categories(audit_plan_name)
        elif sub_category == "Inventory and capital assets":
            records_grouped = fetch_all_inventory_and_capital_assets_sub_categories(audit_plan_name)
        elif sub_category == "MFMA Consequence management":
            records_grouped = fetch_all_mfma_consequences_management_sub_categories(audit_plan_name)
        elif sub_category == "Perf mgmt monitoring reporting - MFMA":
            records_grouped = fetch_all_perf_management_monitoring_reporting_mfma_sub_categories(audit_plan_name)
        elif sub_category == "Purchases payables and payments":
            records_grouped = fetch_all_purchases_payables_and_payments_sub_categories(audit_plan_name)
        elif sub_category == "Revenue receivables and receipts":
            records_grouped = fetch_all_revenue_receivables_and_receipts_sub_categories(audit_plan_name)
        elif sub_category == "Strategic planning and budgeting_Munis":
            records_grouped = fetch_all_strategic_planning_and_budgetting_Munis_sub_categories(audit_plan_name)
    else:
        dispatch = {
            "Committee Meeting Minutes": fetch_committee_meeting_minutes_for_signing,
            "Strategic Documents": fetch_strategic_documents_for_signing,
            "Fraud Reports and Whistle Blowing": fetch_reports_and_whistle_blowing_for_signing,
            "Policies": fetch_policies_for_signing,
            "Prior Year Annual Financial Statements": fetch_prior_year_annual_financial_statements_for_signing,
            "Audit Team": fetch_audit_team_for_signing,
            "Engagement Letters": fetch_engagement_letters_for_signing,
            "Minutes of Meetings": fetch_comppnent_audit_minutes_and_meeting_for_signing,
            "Annual Internal Audit Plan": fetch_annual_internal_audit_for_signing,
            "Audit Action Plan (Upload)": fetch_audit_action_plan_upload_for_signing,
            "Overall Understanding of the Municipality and Its Environment": fetch_overal_understanding_for_municiplaity_environment_for_signing,
            "Risk Assessment (Risk Register)": fetch_risk_assessment_risk_register_for_signing,
            "Risk assessment per assertion": fetch_risk_assessment_and_resoinse_assession_for_signing,
            "Detailed audit plan": fetch_risk_assessment_and_resoinse_assession_for_signing,
            "Evaluation of internal controls": fetch_risk_assessment_and_resoinse_assession_for_signing,
            "Revised risk assessment and detailed audit plan": fetch_risk_assessment_and_resoinse_assession_for_signing,
        }

        if sub_category in dispatch:
            records_grouped = dispatch[sub_category](audit_plan_name, main_category, sub_category)

    return render_template(
        'AuditManagerReviewTeamUpdatesPerAuditReviewandSign.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_plan_name=audit_plan_name,
        main_category=main_category,
        sub_category=sub_category,
        records_to_sign=records_grouped
    )









    
    
    
    


    
    
    
    
# Audit test plans
@app.route('/Audit_Manager_Dashboard_audit_test_plans')
def Audit_Manager_Dashboard_audit_test_plans():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))
    # All of this section for announcement
    user_profile = fetch_user_profile(email)

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'AuditManagerReviewTestPlans.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# Audit Manager announcement
@app.route('/Audit_Manager_Dashboard_Announcement')
def Audit_Manager_Dashboard_Announcement():
    email = session.get('email')
    if not email:
        flash("Please log in.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']

    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Reset after viewing
    set_last_seen_announcement_id(email, latest_id)

    page = int(request.args.get("page", 1))
    per_page = 6
    announcements = fetch_all_announcements(account_type)

    paginated_processes, total_pages, current_page = paginate_processes(
        announcements, page, per_page)

    return render_template(
        'AuditManagerAnnouncement.html',
        user_profile=user_profile,
        announcements=paginated_processes,
        unread_announcement_count=0,
        total_pages=total_pages,
        current_page=current_page
    )

# Audit manager create announcement
@app.route('/Audit_Manager_Dashboard_create_announcement', methods=['GET', 'POST'])
def Audit_Manager_Dashboard_create_announcement():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        subject = request.form.get('announcement_subject')
        message = request.form.get('announcement_message')
        audience = request.form.get('user_role')

        if not all([subject, message, audience]):
            flash("All fields are required.", "danger")
        else:
            success = insert_announcement(email, subject, message, audience)
            if success:
                flash("Announcement posted successfully.", "success")
            else:
                flash("Failed to post announcement.", "danger")

        return redirect(url_for('Audit_Manager_Dashboard_create_announcement'))

    return render_template(
        'AuditManagerCreateAnnouncement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# Audit Manager settings
@app.route('/Audit_Manager_Dashboard_Settings', methods=['GET', 'POST'])
def Audit_Manager_Dashboard_Settings():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        form_email = session.get('email')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        update_user_password(form_email, new_password, confirm_password)
        return redirect(url_for('Audit_Manager_Dashboard_Settings'))

    return render_template(
        'AuditManagerSettings.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


import os
from FUNCTIONS.planning_document import fetch_sub_folder_documents, fetch_templates_by_sub_folder_name, insert_planning_document, fetch_sub_folder_document_counts
from FUNCTIONS.planning_document import fetch_uploaded_documents_grouped_by_folder_and_template_paginated



# Audit Manager planning documents
@app.route('/Audit_Manager_Dashboard_planning_documents', methods=['GET', 'POST'])
def Audit_Manager_Dashboard_planning_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    sub_folder = fetch_sub_folder_documents()
    sub_folder_counts = fetch_sub_folder_document_counts()

    # Handle form submission
    if request.method == 'POST':
        file = request.files.get('file')
        sub_folder_name = request.form.get('sub_folder_name') or request.form.get('subFolderSelect')
        sub_folder_template = request.form.get('sub_folder_template') or request.form.get('templateSelect')
        document_title = request.form.get('minute_titlet')
        upload_folder = os.path.join(app.root_path, 'static/uploads')  # Change as needed

        os.makedirs(upload_folder, exist_ok=True)  # Ensure upload folder exists

        result = insert_planning_document(
            file=file,
            uploaded_by=email,
            sub_folder_name=sub_folder_name,
            sub_folder_template=sub_folder_template,
            document_title=document_title,
            upload_folder=upload_folder
        )

        if result == "success":
            flash("Document uploaded successfully.", "success")
        elif result == "invalid_file":
            flash("Invalid file type. Only PDF, Excel, or CSV allowed.", "danger")
        else:
            flash("An error occurred while uploading the document.", "danger")

        return redirect(url_for('Audit_Manager_Dashboard_planning_documents'))

    return render_template(
        'AuditManagerPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        sub_folder=sub_folder,
        sub_folder_counts=sub_folder_counts
    )



# Audit Manager view all uploaded documents
@app.route('/Audit_Manager_Dashboard_view_all_uploaded_documents')
def Audit_Manager_Dashboard_view_all_uploaded_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    grouped_documents = fetch_uploaded_documents_grouped_by_folder_and_template_paginated()

    return render_template(
        'AuditManagerViewPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        grouped_documents=grouped_documents
    )






# Senior Auditor Section

@app.route('/Senior_Auditor_Dashboard')
def Senior_Auditor_Dashboard():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    junior_auditors = fetch_active_junior_auditors()
    audit_plans = fetch_audit_plans_for_senior_manager(email)

# Pagination
    page = int(request.args.get("page", 1))  # current page from URL
    per_page = 18
    paginated_processes, total_pages, current_page = paginate_processes(
        audit_plans, page, per_page)

    return render_template(
        'SeniorAuditManager.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        junior_auditors=junior_auditors,
        audit_plans=paginated_processes,
        total_pages=total_pages,
        current_page=current_page,
    )

from FUNCTIONS.senior_manager import senior_auditor_fetch_audit_by_id, parse_assignments
@app.route('/Senior_Auditor_Dashboard_assign_to_junior')
def Senior_Auditor_Dashboard_junior_assign():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    junior_auditors = fetch_active_junior_auditors()

    audit_id = request.args.get('audit_id', type=int)
    if not audit_id:
        flash("Missing audit ID.", "danger")
        return redirect(url_for('Senior_Auditor_Dashboard'))

    # Fetch audit record and subcategories
    senior_audit_record, sub_categories_by_category = senior_auditor_fetch_audit_by_id(audit_id, email)

    # Parse senior assignments with full category structure
    senior_audit_record["senior_assignments"] = parse_assignments(
        senior_audit_record.get("Audit_Plan_Risk_Senior_Managers")
    )

    # (Optional: do same for junior assignments if needed in view)
    senior_audit_record["junior_assignments"] = parse_assignments(
        senior_audit_record.get("Audit_Plan_Risk_Junior-Managers")
    )

    # Announcements
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'SeniorAuditManagerAssignAuditTojunior.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        junior_auditors=junior_auditors,
        senior_audit_record=senior_audit_record,
        audit_id=audit_id,
        sub_categories_by_category=sub_categories_by_category
    )
    





@app.route('/Senior_Auditor_Dashboard_submit_audit_plan_update', methods=['POST'])
def Senior_Auditor_Dashboard_submit_audit_plan_update():
    email = session.get('email')
    if not email:
        flash("Session expired. Please log in again.", "danger")
        return redirect(url_for('login'))
    
    
  



    return redirect(url_for('Senior_Auditor_Dashboard'),    
                    )


# Workflow
from FUNCTIONS.sub_category_status import get_sub_category_status  # Adjust to actual path
from FUNCTIONS.senior_auditor_send_to_audit_manager import mark_subcategory_sent_to_audit_manager, bulk_mark_sent_to_audit_manager

@app.route('/Senior_Auditor_Dashboard_workflow', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        audit_plan_name = request.form.get('audit_plan_name')
        sub_category = request.form.get('sub_category')
        main_category = request.form.get('main_category')
        audit_id = request.form.get('audit_id')

        if audit_plan_name and sub_category and main_category:
            success, message = mark_subcategory_sent_to_audit_manager(audit_plan_name, main_category, sub_category)
            flash(message, "success" if success else "warning")

        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id))

    user_profile = fetch_user_profile(email)
    audit_id = request.args.get('audit_id', type=int)
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})

    if not senior_audit_record:
        flash("Audit record not found.", "danger")
        return redirect(url_for('Senior_Auditor_Dashboard'))

    # ✅ Normalize email for matching
    normalized_email = email.strip().lower()

    # ✅ Parse and filter relevant assignments
    all_assignments = parse_assignments(senior_audit_record.get("Audit_Plan_Risk_Senior_Managers"))
    all_assignments = {k.strip().lower(): v for k, v in all_assignments.items()}

    senior_audit_record["senior_assignments"] = {
        normalized_email: all_assignments.get(normalized_email, [])
    }

    # Notifications
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Build sub-category status map
    audit_plan_name = senior_audit_record.get('Audit_Plan_Name')
    sub_category_statuses = {}

    assignments = senior_audit_record["senior_assignments"].get(normalized_email, [])
    for assignment in assignments:
        main_cat = assignment['main_category']
        sub_cat = assignment['sub_category']
        status = get_sub_category_status(audit_plan_name, main_cat, sub_cat)
        sub_category_statuses[(main_cat, sub_cat)] = status



    return render_template(
        'SeniorAuditManagerWorkflow.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        senior_audit_record=senior_audit_record,
        audit_id=audit_id,
        sub_category_statuses=sub_category_statuses  # ✅ Pass to template
    )


# Bulk submit all
@app.route('/Senior_Auditor_Dashboard_bulk_submit_all', methods=['POST'])
def Senior_Auditor_Dashboard_bulk_submit_all():
    email = session.get('email')
    if not email:
        flash("Please log in first.", "warning")
        return redirect(url_for('login'))

    audit_plan_name = request.form.get('audit_plan_name')
    audit_id = request.form.get('audit_id')

    if not audit_plan_name or not audit_id:
        flash("Missing audit information.", "danger")
        return redirect(url_for('Senior_Auditor_Dashboard'))

    # Get only THIS auditor’s assigned subcategories
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email)
    normalized_email = email.strip().lower()
    all_assignments = parse_assignments(senior_audit_record.get("Audit_Plan_Risk_Senior_Managers"))
    all_assignments = {k.strip().lower(): v for k, v in all_assignments.items()}
    assigned = all_assignments.get(normalized_email, [])

    if not assigned:
        flash("No assigned subcategories found for this user.", "warning")
        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id))

    # Go through assigned ones only
    success_list = []
    failed_list = []

    for item in assigned:
        main_category = item['main_category']
        sub_category = item['sub_category']
        ok, msg = mark_subcategory_sent_to_audit_manager(audit_plan_name, main_category, sub_category)
        if ok:
            success_list.append(sub_category)
        else:
            failed_list.append((sub_category, msg))

    if success_list:
        flash("Successfully sent to Audit Manager: " + ", ".join(success_list), "success")
    for sub_cat, msg in failed_list:
        flash(f"{sub_cat}: {msg}", "warning")

    return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id))




# Risk based Audit Planning
from FUNCTIONS.risk_based_audit_planning import insert_overall_understanding_of_municipality, insert_risk_register_entry, insert_audit_action_plan_upload, insert_annual_internal_audit_plan
from FUNCTIONS.risk_based_audit_planning import fetch_overall_understanding_record, fetch_risk_register_entry, fetch_annual_internal_audit_plan, fetch_audit_action_plan_uploads
@app.route('/Senior_Auditor_Dashboard_workflow_risk_based_audit_planning', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow_risk_based_audit_planning():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_id = request.args.get('audit_id', type=int) or request.form.get('audit_id', type=int)
    # Normalize sub_category regardless of source (GET or POST)
    sub_category_raw = request.args.get('sub_category') or request.form.get('selected_sub_category', '')
    sub_category = " ".join(sub_category_raw.strip().split())  # Clean leading/trailing + multiple spaces


    if request.method == 'POST':
        try:
            if sub_category == 'Overall Understanding of the Municipality and Its Environment':
                if insert_overall_understanding_of_municipality():
                    flash("Overall Understanding submitted successfully.", "success")
                else:
                    flash("Failed to submit Overall Understanding.", "danger")

            elif sub_category == 'Risk Assessment (Risk Register)':
                if insert_risk_register_entry():
                    flash("Risk Register submitted successfully.", "success")
                else:
                    flash("Failed to submit Risk Register.", "danger")

            elif sub_category == 'Annual Internal Audit Plan':
                if insert_annual_internal_audit_plan():
                    flash("Annual Internal Audit Plan submitted successfully.", "success")
                else:
                    flash("Failed to submit Annual Internal Audit Plan.", "danger")

            elif sub_category == 'Audit Action Plan (Upload)':
                if insert_audit_action_plan_upload():
                    flash("Audit Action Plan uploaded successfully.", "success")
                else:
                    flash("Failed to upload Audit Action Plan.", "danger")

            else:
                flash("Unknown subcategory submitted.", "danger")

        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")

        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id))

    # GET request - render the workflow template
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})
    audit_plan_name = senior_audit_record.get('Audit_Plan_Name')

    # ✅ Fetch prefilled data depending on the subcategory
    data = None
    uploads = None
    if sub_category == 'Overall Understanding of the Municipality and Its Environment':
        data = fetch_overall_understanding_record(email, audit_plan_name)
    elif sub_category == 'Risk Assessment (Risk Register)':
        data = fetch_risk_register_entry(email, audit_plan_name)
    elif sub_category == 'Annual Internal Audit Plan':
        data = fetch_annual_internal_audit_plan(email, audit_plan_name)
    elif sub_category == 'Audit Action Plan (Upload)':
        data = fetch_audit_action_plan_uploads(email, audit_plan_name)



    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    return render_template(
        'SeniorAuditManagerWorkflowRIskBasedAuditPlanning.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_id=audit_id,
        selected_sub_category=sub_category,
        senior_audit_record=senior_audit_record,
        data=data  # ✅ Pass preloaded form data if any
    )

from flask import send_file
from io import BytesIO
@app.route('/view_uploaded_document/<int:doc_id>')
def view_uploaded_document(doc_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        tables = [
            ("Audit_Planning_Audit_Action_Plan_Upload", 
             "Audit_Planning_Audit_Action_Plan_Upload_original_filename", 
             "Audit_Planning_Audit_Action_Plan_Upload_Document_Upload"),
            ("Audit_Planning_Committee_Meeting_Minutes", 
             "Audit_Planning_Committee_Meeting_Minutes_Document_Upload_original_filename", 
             "Audit_Planning_Committee_Meeting_Minutes_Document_Upload"),
            ("Audit_Planning_Fraud_Reports_and_Whistle_Blowing", 
             "Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload_original_filename", 
             "Audit_Planning_Fraud_Reports_and_Whistle_Blowing_Document_Upload"),
            ("Audit_Planning_Policies", 
             "Audit_Planning_Policies_Document_Upload_original_filename", 
             "Audit_Planning_Policies_Document_Upload"),
            ("Audit_Planning_Prior_Year_Annual_Financial_Statements", 
             "Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload_original_filename", 
             "Audit_Planning_Prior_Year_Annual_Financial_Statements_Document_Upload"),
            ("Audit_Planning_Strategic_Documents", 
             "Audit_Planning_Strategic_Documents_Document_Upload_original_filename", 
             "Audit_Planning_Strategic_Documents_Document_Upload")
        ]

        for table, filename_col, file_col in tables:
            cursor.execute(f"""
                SELECT {filename_col}, {file_col}
                FROM [AuditPlanningDatabase].[dbo].[{table}]
                WHERE id = ?
            """, (doc_id,))
            row = cursor.fetchone()
            if row:
                filename, filedata = row
                return send_file(BytesIO(filedata), download_name=filename, as_attachment=False)

        return "File not found", 404

    except Exception as e:
        print("Error serving file:", e)
        return "Internal server error", 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    
    
# Miniutes and Meeting Report workflow
from FUNCTIONS.senior_auditor_submit_miniutes import senior_auditor_Committee_Meeting_Minutes, senior_auditor_Fraud_Reports_and_Whistle_Blowing, senior_auditor_Policies, senior_auditor_Prior_Year_Annual_Financial_Statements, senior_auditor_Strategic_Documents
from FUNCTIONS.senior_auditor_submit_miniutes import fetch_committee_minutes_and_report, fetch_fradu_reports_and_whitel_blowing, fetch_prior_year_end_financial_statements, fetch_policies, fetch_strategic_documents

@app.route('/Senior_Auditor_Dashboard_workflow_Minutes_and_meeting', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow_Minutes_and_meeting():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_id = request.args.get('audit_id', type=int) or request.form.get('audit_id', type=int)
    sub_category = request.args.get('sub_category') or request.form.get('selected_sub_category')

    if request.method == 'POST':
        try:
            if sub_category == 'Committee Meeting Minutes':
                if senior_auditor_Committee_Meeting_Minutes():
                    flash("Committee Meeting Minutes uploaded successfully.", "success")
                else:
                    flash("Failed to upload Committee Meeting Minutes.", "danger")

            elif sub_category == 'Fraud Reports and Whistle Blowing':
                if senior_auditor_Fraud_Reports_and_Whistle_Blowing():
                    flash("Fraud Reports and Whistle Blowing uploaded successfully.", "success")
                else:
                    flash("Failed to upload Fraud Reports and Whistle Blowing.", "danger")

            elif sub_category == 'Policies':
                if senior_auditor_Policies():
                    flash("Policies document uploaded successfully.", "success")
                else:
                    flash("Failed to upload Policies document.", "danger")

            elif sub_category == 'Prior Year Annual Financial Statements':
                if senior_auditor_Prior_Year_Annual_Financial_Statements():
                    flash("Prior Year Annual Financial Statements uploaded successfully.", "success")
                else:
                    flash("Failed to upload Prior Year Annual Financial Statements.", "danger")

            elif sub_category == 'Strategic Documents':
                if senior_auditor_Strategic_Documents():
                    flash("Strategic Documents uploaded successfully.", "success")
                else:
                    flash("Failed to upload Strategic Documents.", "danger")

            else:
                flash("Unknown subcategory submitted.", "danger")

        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")

        # Redirect after processing form
        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id, sub_category=sub_category))
    # GET request - render the workflow template
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})
    audit_plan_name = senior_audit_record.get('Audit_Plan_Name')
    
    data = None
    
    if sub_category == 'Committee Meeting Minutes':
        data = fetch_committee_minutes_and_report(email, audit_plan_name)
    elif sub_category == 'Fraud Reports and Whistle Blowing':
        data = fetch_fradu_reports_and_whitel_blowing(email, audit_plan_name)
    elif sub_category == 'Prior Year Annual Financial Statements':
        data = fetch_prior_year_end_financial_statements(email, audit_plan_name)
    elif sub_category == 'Policies':
        data = fetch_policies(email, audit_plan_name)
    elif sub_category == 'Strategic Documents':
        data = fetch_strategic_documents(email, audit_plan_name)

    # GET request - render the template
    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})

    return render_template(
        'SeniorAuditManagerWorkflowMinutesandMeeting.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_id=audit_id,
        selected_sub_category=sub_category,
        senior_audit_record=senior_audit_record,
       
            data=data,
    committee_minutes=data if sub_category == 'Committee Meeting Minutes' else [],
    fraud_reports=data if sub_category == 'Fraud Reports and Whistle Blowing' else [],
    policies=data if sub_category == 'Policies' else [],
    prior_year_statements=data if sub_category == 'Prior Year Annual Financial Statements' else [],
    strategic_documents=data if sub_category == 'Strategic Documents' else []
    )



    
    
#Component audit planning and report
from FUNCTIONS.component_audit_and_communication import senior_auditor_component_audit_planning_and_communication_Minutes_of_Meetings, senior_auditor_component_audit_planning_and_communication_Engagement_Letters, senior_auditor_component_audit_planning_and_communication_Audit_Team
@app.route('/Senior_Auditor_Dashboard_workflow_component_audit_and_communication', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow_component_audit_and_communication():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))
    
    audit_id = request.args.get('audit_id', type=int) or request.form.get('audit_id', type=int)
    sub_category = request.args.get('sub_category') or request.form.get('selected_sub_category')
    

    audit_id = request.args.get('audit_id', type=int)  # ✅ Capture audit_id from URL
    if request.method == 'POST':
        try:
            if sub_category == 'Minutes of Meetings':
                if senior_auditor_component_audit_planning_and_communication_Minutes_of_Meetings():
                    flash("Minutes of Meetings uploaded successfully.", "success")
                else:
                    flash("Failed to upload Minutes of Meetings.", "danger")

            elif sub_category == 'Engagement Letters':
                if senior_auditor_component_audit_planning_and_communication_Engagement_Letters():
                    flash("Engagement Letters uploaded successfully.", "success")
                else:
                    flash("Failed to upload Engagement Letters.", "danger")

            elif sub_category == 'Audit Team':
                if senior_auditor_component_audit_planning_and_communication_Audit_Team():
                    flash("Audit Team document uploaded successfully.", "success")
                else:
                    flash("Failed to upload Audit Team document.", "danger")

            else:
                flash("Unknown subcategory submitted.", "danger")

        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")

        # Redirect after processing form
        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id, sub_category=sub_category))

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})   

   

    return render_template(
        'SeniorAuditManagerWorkflowComponentAuditandCommunication.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_id=audit_id,
                selected_sub_category=sub_category,
        senior_audit_record=senior_audit_record
        
    )
    
# Business process
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import fetch_existing_auditee_info, insert_auditee_into_all_cash_equivalence_tables
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_new_bank_and_cash_balances
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Recordings
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Reconsiling
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Raveguarding_of_cash_and_its_equivalence

from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_short_term_deposits_new_deposits
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_short_term_deposits_Withdrawals
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_short_term_deposits_Recording
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_short_term_deposits_Reconciling


from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Investments_management_of_investments
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Investments_new_investments
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_Investments_withdrawals
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_investments_recordings
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import insert_investments_Reconciling
from FUNCTIONS.Senior_audit_manager_business_function_Cash_and_cash_equivalents import update_all_cash_and_cash_equivalents_to_performed


# Inventory and capital asset
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import fetch_existing_auditee_info_inventory

#A capital test
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_auditee_into_all_inventory_and_capital_asset_tables
#B capital test
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_asset_management_Inventory_and_capital_assets
#C
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_construction_Inventory_and_capital_assets 

#D capital test
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_asset_count_and_reconcilliation_Inventory_and_capital_assets 


#E capital test
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_valuation_of_capital_asset_Inventory_and_capital_assets 
#F capital test
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_income_tax_consideration_Inventory_and_capital_assets 


from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_derecognization_of_asset_Inventory_and_capital_assets


from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_inventory_recognition_inventory
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_production_inventory
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_dinventory_management_inventory
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_inventory_count_and_reconcilliation_inventory
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_inventory_valuation_inventory
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_derecognization_of_asset_Inventory_and_inventory

from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_detection_of_errors_correction_test_errors
from FUNCTIONS.Senior_audit_manager_business_function_Inventory_and_capital_assets import insert_correction_of_errors_correction_test_errors, update_all_inventory_and_capital_assets_to_performed


# Third category
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_auditee_into_mfma_business_process_tables 
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import fetch_existing_auditee_info_mfma_consequences_management
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_management_system
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_structure_for_consequence_management
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_reporting_of_allegations
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_process_of_dealing_with_unathorized_expenditures
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_process_for_dealing_with_irregular_expenditure
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_process_for_dealing_with_fruitless_and_wasteful_expenditures
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_investigation_of_allegations_of_financial_misconduct_fraud_and_other_improper_conduct
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import insert_mfma_consequence_management_compliance_prior_year_end_findings
from FUNCTIONS.Senior_audit_manager_business_function_MFMA_Consequence_management import update_all_mfma_consequences_table_results_to_performed


# Fifth Category
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import fetch_existing_preview_data_for_perf_mgmt_monitoring_reporting
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import insert_auditee_into_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring_tables
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_general
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_performance_monitoring_and_in_year_revision
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_annual_performance_review_and_reporting
from FUNCTIONS.Senior_audit_manager_business_function_Perf_mgmt_monitoring_reporting_MFMA import update_all_Perf_mgmt_monitoring_reporting_to_performed


# Sixth Category
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_auditee_into_all_purchases_and_payables_tables
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import fetch_all_purchases_and_payables_info
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_services_nature_of_services_income_tax_considerations
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_services_need_for_procurement_and_budget_management
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_services_ordering
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_services_Receiving
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_and_payment_recording_of_payment
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_and_payment_controls_over_eft
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_and_payment_making_the_eft
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_and_payment_recording_of_payment_flow
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import insert_purchase_payable_and_payment_income_tax_consideratons_and_deductions_if_applicable
from FUNCTIONS.Senior_audit_manager_business_function_Purchases_payables_and_payments import update_all_purchase_payable_and_payment_to_performed


# Eigth Category
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_auditee_into_all_Revenue_receivables_and_receipts_tables
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import fetch_all_Revenue_receivables_and_receipts_info
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import update_all_revenue_receivables_last_category_to_performed

from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_receivables_and_receipts_Appropriated_funds
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_receivables_and_receipts_conditional_grants_allocations_statutory_funds
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_receivables_and_receipts_own_non_exchange_revenue
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_receivables_and_receipts_other_non_exchange_income


from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_revenue_management_system
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_request_for_delievry_of_services
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_services
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_property_rates_municipalities_and_municipal_entities_only
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_frequency_of_invoicing
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_and_approval_to_sell_goods
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_goods_revenue_exchange
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing_again_revenue_exchange


from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_revenue_management_systems
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_receibale_master_data_control
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_recording_of_receivaibles
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_managing_receibles_last_one


from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_receipts_cash_receipts
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_electronic_paymemts_received
from FUNCTIONS.Senior_audit_manager_business_function_Revenue_receivables_and_receipts import insert_Revenue_exchange_Revenue_receivables_and_receipts_recording_of_receipts_last_category

#SCM
from FUNCTIONS.Senior_audit_manager_business_function_SCM_system import insert_auditee_into_all_scm_tables_tables



#Strategic planning and budgeting_Munis
from FUNCTIONS.Senior_audit_manager_business_function_Strategic_planning_and_budgeting_Munis import (insert_auditee_into_all_strategic_planning_and_budgetting_munis_tables,
                                                                                                     fetch_all_strategic_planning_and_budgetting_munis_info,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_strategic_planning_idp_planning_process,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_strategic_planning_drafting_the_idp,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_strategic_planning_adoption_of_the_idp,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_implementation_of_the_idp_comment,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_ammendment_to_the_idp_only_if_ammended_during_the_year,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_the_annual_budget,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_approval_of_the_annual_budget,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_publication_of_annual_budget,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_development_and_approval_of_the_sdbip,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_revision_of_the_sdbip,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_and_revision_of_the_adjustment_budget,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_dbudget_implementation_and_monitoring,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_planning,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_budgets,
                                                                                                     insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_reporting_on_the_budget_implementation,
                                                                                                     update_all_Strategic_planning_and_budgeting_Munis_to_performed
                                                                                                     )




@app.route('/Senior_Auditor_Dashboard_workflow_business_process', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow_business_process():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_id = request.args.get('audit_id', type=int) or request.form.get('audit_id', type=int)
    sub_category = request.args.get('sub_category') or request.form.get('selected_sub_category')
    sub_sub_category = request.args.get('sub_sub_category')  # ✅ Used to trigger the correct insert

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})
    audit_plan_name = request.form.get("Audit_Plan_Name") or senior_audit_record.get("Audit_Plan_Name")
    carried_out_by = email
   
    if request.method == 'POST':
        try:
            if not audit_plan_name:
                flash("Missing audit plan name.", "danger")
                return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id, sub_category=sub_category))

# First Category
            if sub_category == "Cash and cash equivalents":
                # Cash and Cash Equivalence auditee
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_cash_equivalence_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully.", "success")
                    
                    # Cash and Cash Equivalence cash and cash equivalence
                elif sub_sub_category == "New Bank and Cash Balances":
                    insert_new_bank_and_cash_balances(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                elif sub_sub_category == "Recordings":
                    insert_Recordings(request.form, audit_plan_name, carried_out_by)
                    # flash("Recordings saved successfully.", "success")
                elif sub_sub_category == "Reconsiling":
                    insert_Reconsiling(request.form, audit_plan_name, carried_out_by)
                    # flash("Reconsiling saved successfully.", "success")
                elif sub_sub_category == "Safe-guarding":
                    insert_Raveguarding_of_cash_and_its_equivalence(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                    
                    # Cash and Cash Equivalence short term deposits
                    
                elif sub_sub_category == "Short Term Deposit New Deposit":
                    insert_short_term_deposits_new_deposits(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                    
                elif sub_sub_category == "Short Term Deposit Withdrawals":
                    insert_short_term_deposits_Withdrawals(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                    
                elif sub_sub_category == "Short Term Deposit Recording":
                    insert_short_term_deposits_Recording(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                    
                elif sub_sub_category == "Short Term Deposit Reconciling":
                    insert_short_term_deposits_Reconciling(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")

                # Cash and Cash Equivalence Investments
                elif sub_sub_category == "Investments Management of Investments":
                    insert_Investments_management_of_investments(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                elif sub_sub_category == "Investments New Investments":
                    insert_Investments_new_investments(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                elif sub_sub_category == "Investments Withdrawals":
                    insert_Investments_withdrawals(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                elif sub_sub_category == "Investments Recordings":
                    insert_investments_recordings(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")
                elif sub_sub_category == "Investments Reconciling":
                    insert_investments_Reconciling(request.form, audit_plan_name, carried_out_by)
                    # flash("Safe-guarding of cash and its equivalence saved successfully.", "success")

                # ✅ Trigger investment status update when mark_complete button is clicked
                elif request.form.get("mark_complete") == "yes":
                    update_all_cash_and_cash_equivalents_to_performed(audit_plan_name)

                # else:
                #     flash(f"Unknown Cash and Cash Equivalents section: {sub_sub_category}", "danger")

# Second category
            elif sub_category == "Inventory and capital assets":
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_inventory_and_capital_asset_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully.", "success")
                    
                    # A Capital Aset
                elif sub_sub_category == "Asset management":
                    insert_asset_management_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    # B Capital Aset
                elif sub_sub_category == "Construction (If Applicable)":
                    insert_construction_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    # C Capital Aset
                elif sub_sub_category == "Asset Counts and Reconciliation":
                    insert_asset_count_and_reconcilliation_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # D Capital Aset
                elif sub_sub_category == "Valuation of Capital Assets":
                    insert_valuation_of_capital_asset_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # E Capital Aset
                elif sub_sub_category == "Income tax considerations - capital allowances (if applicable)":
                    insert_income_tax_consideration_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # F Capital Aset
                elif sub_sub_category == "Derecognition of assets":
                    insert_derecognization_of_asset_Inventory_and_capital_assets(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                # A Inventory
                elif sub_sub_category == "Inventory Inventory recognition":
                    insert_inventory_recognition_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    # b Inventory
                elif sub_sub_category == "Inventory Production":
                    insert_production_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # c Inventory
                elif sub_sub_category == "Inventory Inventory Management":
                    insert_dinventory_management_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # D Inventory
                elif sub_sub_category == "Inventory Inventory counts and reconciliation":
                    insert_inventory_count_and_reconcilliation_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # E Inventory
                elif sub_sub_category == "Inventory Inventory Valuation":
                    insert_inventory_valuation_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # F Inventory
                elif sub_sub_category == "Inventory Derecognition of assets":
                    insert_derecognization_of_asset_Inventory_and_inventory(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # A Correction Test Errors
                elif sub_sub_category == "Correction Test Errors Detection of Errors":
                    insert_detection_of_errors_correction_test_errors(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # B Correction Test Errors
                elif sub_sub_category == "Correction Test Errors Correction Test Errors":
                    insert_correction_of_errors_correction_test_errors(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                elif request.form.get("mark_complete") == "yes":
                    update_all_inventory_and_capital_assets_to_performed(audit_plan_name)
 # Third category              
            elif sub_category == "MFMA Consequence management":
                if sub_sub_category == "auditee":
                    insert_auditee_into_mfma_business_process_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully.", "success")
                    
                    # A). Process Flow: Compliance management system
                elif sub_sub_category == "Compliance management system":
                    insert_mfma_consequence_management_compliance_management_system(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    
                    # B). Process Flow: Structures for consequence management
                elif sub_sub_category == "Structures for consequence management":
                    insert_mfma_consequence_management_compliance_structure_for_consequence_management(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # C). Process Flow: Reporting of Allegations
                elif sub_sub_category == "Reporting of Allegations":
                    insert_mfma_consequence_management_compliance_reporting_of_allegations(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                        # D). Process Flow: Process for dealing with Unauthorised Expenditure
                elif sub_sub_category == "Process for dealing with Unauthorised Expenditure":
                    insert_mfma_consequence_management_compliance_process_of_dealing_with_unathorized_expenditures(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                        # E). Process Flow: Process for dealing with Irregular Expenditure
                elif sub_sub_category == "Process for dealing with Irregular Expenditure":
                    insert_mfma_consequence_management_compliance_process_for_dealing_with_irregular_expenditure(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                        # F). Process Flow: Process for dealing with Fruitless and Wasteful Expenditure
                elif sub_sub_category == "Process for dealing with Fruitless and Wasteful Expenditure":
                    insert_mfma_consequence_management_compliance_process_for_dealing_with_fruitless_and_wasteful_expenditures(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                        # G). Process Flow: Investigation of allegations of financial misconduct, fraud and other improper conduct
                elif sub_sub_category == "Investigation of allegations of financial misconduct, fraud and other improper conduct":
                    insert_mfma_consequence_management_compliance_investigation_of_allegations_of_financial_misconduct_fraud_and_other_improper_conduct(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                        # H). Process Flow: Prior year audit findings
                elif sub_sub_category == "Prior year audit findings":
                    insert_mfma_consequence_management_compliance_prior_year_end_findings(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                elif request.form.get("mark_complete") == "yes":
                    update_all_mfma_consequences_table_results_to_performed(audit_plan_name)
 # Fifth category              
            elif sub_category == "Perf mgmt monitoring reporting - MFMA":
                if sub_sub_category == "auditee":
                    insert_auditee_into_Perf_mgmt_monitoring_reporting_MFMA_Performance_monitoring_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully.", "success")
                    
                    # A). Process Flow: Establish a Performance Management System
                elif sub_sub_category == "Establish a Performance Management System":
                    insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # B). Process Flow: General
                elif sub_sub_category == "General":
                    insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_general(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                     
                    # C). Process Flow: Performance monitoring and in-year revision of plans
                elif sub_sub_category == "Performance monitoring and in-year revision of plans":
                    insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_performance_monitoring_and_in_year_revision(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                      
                    # D). Process Flow: Annual performance review and reporting
                elif sub_sub_category == "Annual performance review and reporting":
                    insert_Perf_mgmt_monitoring_reporting_establish_a_performance_management_system_annual_performance_review_and_reporting(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                elif request.form.get("mark_complete") == "yes":
                    update_all_Perf_mgmt_monitoring_reporting_to_performed(audit_plan_name)
                    
                    
                    
# Sixth category
            elif sub_category == "Purchases payables and payments":
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_purchases_and_payables_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully.", "success")
                    
                    # A Nature of services (Income tax considerations (if applicable)
                elif sub_sub_category == "Nature of services (Income tax considerations (if applicable)":
                    insert_purchase_payable_services_nature_of_services_income_tax_considerations(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # B Need for procurement/ Budget management   
                elif sub_sub_category == "Need for procurement/ Budget management":
                    insert_purchase_payable_services_need_for_procurement_and_budget_management(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    # C
                elif sub_sub_category == "Ordering":
                    insert_purchase_payable_services_ordering(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # D
                elif sub_sub_category == "Receiving":
                    insert_purchase_payable_services_Receiving(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # A
                elif sub_sub_category == "Recording of payable":
                    insert_purchase_payable_and_payment_recording_of_payment(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")
                                       
                    # B
                elif sub_sub_category == "Controls over EFT":
                    insert_purchase_payable_and_payment_controls_over_eft(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")    
                                    
                    # C
                elif sub_sub_category == "Making the EFT":
                    insert_purchase_payable_and_payment_making_the_eft(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                    
                    # D
                elif sub_sub_category == "Recording of Payments":
                    insert_purchase_payable_and_payment_recording_of_payment_flow(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # E
                elif sub_sub_category == "Income tax considerations - Deductions (if applicable)":
                    insert_purchase_payable_and_payment_income_tax_consideratons_and_deductions_if_applicable(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")
                elif request.form.get("mark_complete") == "yes":
                    update_all_purchase_payable_and_payment_to_performed(audit_plan_name)

# Seventh Category
            elif sub_category == "Revenue receivables and receipts":
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_Revenue_receivables_and_receipts_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully and data capturing started.", "success")
                    
                                   
                    # 1. Revenue Non Exchange

                    # A). Process Flow: Appropriated funds / Equitable share/ Unconditional allocations Comment

                elif sub_sub_category == "Appropriated funds / Equitable share/ Unconditional allocations Comment":
                    insert_Revenue_receivables_and_receipts_Appropriated_funds(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # B). Process Flow: Conditional grants / allocations / Statutory funds
                elif sub_sub_category == "Conditional grants / allocations / Statutory funds":
                    insert_Revenue_receivables_and_receipts_conditional_grants_allocations_statutory_funds(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # C). Process Flow: Own non-exchange revenue
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # D). Process Flow: Other non-exchange income (e.g. interest, dividends, etc.)
                elif sub_sub_category == "Other non-exchange income (e.g. interest, dividends, etc.)":
                    insert_Revenue_receivables_and_receipts_other_non_exchange_income(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # 2. Revenue Exchange

                    # A). Process Flow: Revenue management system
                elif sub_sub_category == "Revenue management system":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_revenue_management_system(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # B). Process Flow: Receiving orders / requests for delivery of services
                elif sub_sub_category == "Receiving orders / requests for delivery of services":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_request_for_delievry_of_services(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # C). Process Flow: Delivering services
                elif sub_sub_category == "Delivering services":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_services(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # D). Process Flow: Invoicing
                elif sub_sub_category == "Invoicing":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # E). Process Flow: Property rates: Municipalities andd municipal entities (only)
                elif sub_sub_category == "Property rates: Municipalities andd municipal entities (only)":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_property_rates_municipalities_and_municipal_entities_only(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # F). Process Flow: Frequency of invoicing
                elif sub_sub_category == "Frequency of invoicing":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_frequency_of_invoicing(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # G). Process Flow: Receiving orders / approval to sell goods
                elif sub_sub_category == "Receiving orders / approval to sell goods":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receiving_orders_and_approval_to_sell_goods(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # H). Process Flow: Delivering goods
                elif sub_sub_category == "Revenue Exchange Delivering goods":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_deliverying_goods_revenue_exchange(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # I). Process Flow: Invoicing
                elif sub_sub_category == "Invoicing Again":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_invoicing_again_revenue_exchange(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # 3. Receivables

                    # A). Process Flow: Revenue management system
                elif sub_sub_category == "Receivables Revenue management system":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_revenue_management_systems(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # B). Process Flow: Receivables master data control
                elif sub_sub_category == "Receivables master data control":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_receibale_master_data_control(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # C). Process Flow: Recording of receivable
                elif sub_sub_category == "Recording of receivable Receibales":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_recording_of_receivaibles(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # D). Process Flow: Managing receivables
                elif sub_sub_category == "Managing receivables last one":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receivables_managing_receibles_last_one(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")



                    # 4. Receipts

                    # A). Process Flow: Cash receipts
                elif sub_sub_category == "Receipts Cash receipts":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_receipts_cash_receipts(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # B). Process Flow: Electronic payments received
                elif sub_sub_category == "Electronic payments received":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_electronic_paymemts_received(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")

                    # C). Process Flow: Recording of receipts
                elif sub_sub_category == "Recording of receipts last category":
                    insert_Revenue_exchange_Revenue_receivables_and_receipts_recording_of_receipts_last_category(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                
                # To mark all eigth category as complete
                elif request.form.get("mark_complete") == "yes":
                    update_all_revenue_receivables_last_category_to_performed(audit_plan_name)
                    
                    
# SCM Functions
            elif sub_category == "SCM system":
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_Revenue_receivables_and_receipts_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully and data capturing started.", "success")
                    
                                   
                    # 1. SCM Systems
                    
                    
                    # Main category : SCM Systems

                    # A). Process Flow: SCM Function

                elif sub_sub_category == "Appropriated funds / Equitable share/ Unconditional allocations Comment":
                    insert_Revenue_receivables_and_receipts_Appropriated_funds(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # B). Process Flow: SCM governance
                elif sub_sub_category == "Conditional grants / allocations / Statutory funds":
                    insert_Revenue_receivables_and_receipts_conditional_grants_allocations_statutory_funds(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")


                    # C). C). Process Flow: Conflict of interests and combating the abuse of the SCM system
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # D). Process Flow: Annual procurement plan
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # E). Process Flow: Delegation of powers
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # F). Process Flow: List of prospective suppliers
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # G). Process Flow: Procurement processes
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # H). Process Flow: Bid committees
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # I). Process Flow: Tax clearance certificates of foreign suppliers
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # J). Process Flow: Contract management
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # K). Process Flow: Local content
                elif sub_sub_category == "Own non-exchange revenue":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # SCM systems and policy
                    
                    
                    # A Requirements for SCM policy 1
                elif sub_sub_category == "Requirements for SCM policy 1":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                    # B Requirements for SCM policy 2
                    
                elif sub_sub_category == "Requirements for SCM policy 2":
                    insert_Revenue_receivables_and_receipts_own_non_exchange_revenue(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                # To mark all eigth category as complete
                elif request.form.get("mark_complete") == "yes":
                    update_all_revenue_receivables_last_category_to_performed(audit_plan_name)

# Strategic planning and budgeting_Munis
            elif sub_category == "Strategic planning and budgeting_Munis":
                
                if sub_sub_category == "auditee":
                    insert_auditee_into_all_strategic_planning_and_budgetting_munis_tables(request.form, audit_plan_name, carried_out_by)
                    flash("Auditee saved successfully and data capturing started.", "success")
                    
                # Strategic Planning
                # A). Process Flow: IDP Planning Process
                elif sub_sub_category == "A IDP Planning Process":
                    insert_Strategic_planning_and_budgeting_Munis_strategic_planning_idp_planning_process(request.form, audit_plan_name, carried_out_by)
                    # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                # # B). Process Flow: Drafting the IDP
                elif sub_sub_category == "B Drafting the IDP":
                    insert_Strategic_planning_and_budgeting_Munis_strategic_planning_drafting_the_idp(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")
                
                # # C). Process Flow: Adoption of the IDP
                elif sub_sub_category == "C Adoption of the IDP":
                    insert_Strategic_planning_and_budgeting_Munis_strategic_planning_adoption_of_the_idp(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                # # Annual Planning and Budgetting
                
                # # A). Implementation of the IDP Comment
                elif sub_sub_category == "A Implementation of the IDP Comment":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_implementation_of_the_idp_comment(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success") 
                    
                                   
                # # B). Process Flow: Amendments to the IDP (This will only apply if the IDP was reviewed or amended during the year)
                elif sub_sub_category == "B Amendments to the IDP (This will only apply if the IDP was reviewed or amended during the year)":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_ammendment_to_the_idp_only_if_ammended_during_the_year(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")  
                    
                                  
                # # C). Process Flow: Drafting the annual budget
                elif sub_sub_category == "C Drafting the annual budget":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_the_annual_budget(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")  
                    
                                  
                # # D). Process Flow: Approval of the Annual Budget
                elif sub_sub_category == "D Approval of the Annual Budget":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_approval_of_the_annual_budget(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                # # E). Process Flow: Publication of the Annual Budget
                elif sub_sub_category == "E Publication of the Annual Budget":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_publication_of_annual_budget(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")
                    
                                    
                # # F). Process Flow: Development and approval of the SDBIP
                elif sub_sub_category == "F Development and approval of the SDBIP":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_development_and_approval_of_the_sdbip(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # G). Process Flow: Revision of the SDBIP
                elif sub_sub_category == "G Revision of the SDBIP":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_revision_of_the_sdbip(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # H). Process Flow: Drafting and revision of the adjustment budget
                elif sub_sub_category == "H Drafting and revision of the adjustment budget":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_drafting_and_revision_of_the_adjustment_budget(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # I). Process Flow: Budget Implementation and monitoring
                elif sub_sub_category == "I Budget Implementation and monitoring":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_dbudget_implementation_and_monitoring(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # J). Process Flow: Reporting on budget implementation
                elif sub_sub_category == "J Reporting on budget implementation":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_reporting_on_the_budget_implementation(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # K). Process Flow: Annual Planning
                elif sub_sub_category == "K Annual Planning":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_planning(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                
                
                
                # # L). Process Flow: Annual budgets   
                elif sub_sub_category == "L Annual budgets":
                    insert_Strategic_planning_and_budgeting_Munis_annual_planning_and_budgetting_annual_budgets(request.form, audit_plan_name, carried_out_by)
                #     # flash("New Bank and Cash Balances saved successfully.", "success")                    


                # # To mark all eigth category as complete
                elif request.form.get("mark_complete") == "yes":
                    update_all_Strategic_planning_and_budgeting_Munis_to_performed(audit_plan_name)
                    
                    


















                
                # To mark all eigth category as complete
                elif request.form.get("mark_complete") == "yes":
                    update_all_revenue_receivables_last_category_to_performed(audit_plan_name)
                    
                    
                    
                    
                    
                    



            else:  
                flash(f"Unsupported sub_category: {sub_category}", "danger")

        except Exception as e:
            flash(f"Error occurred: {str(e)}", "danger")

        return redirect(url_for('Senior_Auditor_Dashboard_workflow_business_process', audit_id=audit_id, sub_category=sub_category))

    auditee_data = fetch_existing_auditee_info(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_inventory = fetch_existing_auditee_info_inventory(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_mfma_consequence = fetch_existing_auditee_info_mfma_consequences_management(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_perf_management = fetch_existing_preview_data_for_perf_mgmt_monitoring_reporting(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_purchase_payable_and_payment= fetch_all_purchases_and_payables_info(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_revenue_receivables_and_receipts= fetch_all_Revenue_receivables_and_receipts_info(senior_audit_record.get("Audit_Plan_Name", ""))
    auditee_data_strategic_planning_and_budgetting_munis= fetch_all_strategic_planning_and_budgetting_munis_info(senior_audit_record.get("Audit_Plan_Name", ""))

    return render_template(
        'SeniorAuditManagerWorkflowBusinessProcess.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_id=audit_id,
        selected_sub_category=sub_category,
        senior_audit_record=senior_audit_record,
        auditee_data=auditee_data,
        auditee_data_inventory=auditee_data_inventory,
        auditee_data_mfma_consequence=auditee_data_mfma_consequence,
        auditee_data_perf_management=auditee_data_perf_management,
        auditee_data_purchase_payable_and_payment=auditee_data_purchase_payable_and_payment,
        auditee_data_revenue_receivables_and_receipts=auditee_data_revenue_receivables_and_receipts,
        auditee_data_strategic_planning_and_budgetting_munis=auditee_data_strategic_planning_and_budgetting_munis
    )








# Assessment and response
from FUNCTIONS.risk_assessment_and_response import senior_auditor_Risk_assessment_per_assertion
from FUNCTIONS.risk_assessment_and_response_evaluation import senior_auditor_evaluation_of_internal_control
from FUNCTIONS.risk_assessment_and_response_detailed_plan import senior_auditor_detailed_planning 
from FUNCTIONS.risk_assessment_and_response_fetch_all_details import fetch_all_risk_response_data, transform_columns_to_rows
from FUNCTIONS.risk_assessment_and_response_revised import senior_auditor_revised_risk_plan
@app.route('/Senior_Auditor_Dashboard_workflow_risk_assessment_and_response', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_workflow_risk_assessment_and_response():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    audit_id = request.args.get('audit_id', type=int) or request.form.get('audit_id', type=int)
    sub_category = (request.args.get('sub_category') or request.form.get('selected_sub_category') or '').strip()
    sub_category = " ".join(sub_category.split())  # Normalize spaces

    if request.method == 'POST':
        try:
            if sub_category == 'Risk assessment per assertion':
                if senior_auditor_Risk_assessment_per_assertion():
                    flash("Risk assessment per assertion successfully saved.", "success")
                else:
                    flash("Failed to save Risk assessment per assertion.", "danger")
            elif sub_category == 'Evaluation of internal controls':
                if senior_auditor_evaluation_of_internal_control():
                    flash("Evaluation of internal controls successfully saved.", "success")
                else:
                    flash("Failed to submit Evaluation of internal controls.", "danger")
            elif sub_category == 'Detailed audit plan':
                if senior_auditor_detailed_planning():
                    flash("Detailed audit plan successfully saved.", "success")
                else:
                    flash("Failed to save Detailed audit plan.", "danger")
                    
            elif sub_category == 'Revised risk assessment and detailed audit plan':
                if senior_auditor_revised_risk_plan():
                    flash("Revised risk assessment and detailed audit plan audit plan successfully saved.", "success")
                else:
                    flash("Failed to save Revised risk assessment and detailed audit plan audit plan.", "danger")
            else:
                flash("Unknown subcategory submitted.", "danger")
        except Exception as e:
            flash(f"An error occurred: {str(e)}", "danger")

        return redirect(url_for('Senior_Auditor_Dashboard_workflow', audit_id=audit_id, sub_category=sub_category))

    # Handle GET request
    senior_audit_record, _ = senior_auditor_fetch_audit_by_id(audit_id, email) if audit_id else ({}, {})
    audit_plan_name = senior_audit_record.get('Audit_Plan_Name', '')

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats.get('latest_id', 0)
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # Fetch all relevant prefilled data
    data = fetch_all_risk_response_data(email, audit_plan_name)
    risk_data_json = {
        "risk_rows": data.get("risk_rows", []),
        "detail_rows": data.get("detail_rows", []),
        "revised_rows": data.get("revised_rows", [])
    }

    return render_template(
        'SeniorAuditManagerWorkflowRIskAssessmentandResponse.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        audit_id=audit_id,
        selected_sub_category=sub_category,
        senior_audit_record=senior_audit_record,
        data=data,  # For single-value fields (non-table)
        risk_data_json=risk_data_json ,
        existingInternalControlData=data
    )


# Senior Manager view uploaded documents
@app.route('/Senior_Auditor_Dashboard__view_all_uploaded_documents')
def Senior_Auditor_Dashboard_view_all_uploaded_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    stats = fetch_announcement_stats(user_profile['account_type'])
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    sub_folder = fetch_sub_folder_documents()
    sub_folder_counts = fetch_sub_folder_document_counts()

    grouped_documents = fetch_uploaded_documents_grouped_by_folder_and_template_paginated()

    return render_template(
        'SeniorAuditManagerViewPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        grouped_documents=grouped_documents,
        sub_folder=sub_folder,
        sub_folder_counts=sub_folder_counts
    )




































# seniorManager announcement
@app.route('/Senior_Auditor_Dashboard_Announcement')
def Senior_Auditor_Dashboard_Announcement():
    email = session.get('email')
    if not email:
        flash("Please log in.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']

    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Reset after viewing
    set_last_seen_announcement_id(email, latest_id)

    page = int(request.args.get("page", 1))
    per_page = 6
    announcements = fetch_all_announcements(account_type)

    paginated_processes, total_pages, current_page = paginate_processes(
        announcements, page, per_page)

    return render_template(
        'SeniorAuditManagerAnnouncement.html',
        user_profile=user_profile,
        announcements=paginated_processes,
        unread_announcement_count=0,
        total_pages=total_pages,
        current_page=current_page
    )

# senior manager create announcement
@app.route('/Senior_Auditor_Dashboard_create_announcement', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_create_announcement():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        subject = request.form.get('announcement_subject')
        message = request.form.get('announcement_message')
        audience = request.form.get('user_role')

        if not all([subject, message, audience]):
            flash("All fields are required.", "danger")
        else:
            success = insert_announcement(email, subject, message, audience)
            if success:
                flash("Announcement posted successfully.", "success")
            else:
                flash("Failed to post announcement.", "danger")

        return redirect(url_for('Senior_Auditor_Dashboard_create_announcement'))

    return render_template(
        'SeniorAuditManagerCreateAnnouncement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# senior Manager settings
@app.route('/Senior_Auditor_Dashboard_Settings', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_Settings():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        form_email = session.get('email')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        update_user_password(form_email, new_password, confirm_password)
        return redirect(url_for('Senior_Auditor_Dashboard_Settings'))

    return render_template(
        'SeniorAuditManagerSettings.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )






# Senior manager upload documents
@app.route('/Senior_Auditor_Dashboard_planning_documents', methods=['GET', 'POST'])
def Senior_Auditor_Dashboard_planning_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    sub_folder = fetch_sub_folder_documents()
    sub_folder_counts = fetch_sub_folder_document_counts()

    # Handle form submission
    if request.method == 'POST':
        file = request.files.get('file')
        sub_folder_name = request.form.get('sub_folder_name') or request.form.get('subFolderSelect')
        sub_folder_template = request.form.get('sub_folder_template') or request.form.get('templateSelect')
        document_title = request.form.get('minute_titlet')
        upload_folder = os.path.join(app.root_path, 'static/uploads')  # Change as needed

        os.makedirs(upload_folder, exist_ok=True)  # Ensure upload folder exists

        result = insert_planning_document(
            file=file,
            uploaded_by=email,
            sub_folder_name=sub_folder_name,
            sub_folder_template=sub_folder_template,
            document_title=document_title,
            upload_folder=upload_folder
        )

        if result == "success":
            flash("Document uploaded successfully.", "success")
        elif result == "invalid_file":
            flash("Invalid file type. Only PDF, Excel, or CSV allowed.", "danger")
        else:
            flash("An error occurred while uploading the document.", "danger")

        return redirect(url_for('Audit_Manager_Dashboard_planning_documents'))

    return render_template(
        'SeniorAuditManagerPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        sub_folder=sub_folder,
        sub_folder_counts=sub_folder_counts
    )
    
    
    
    

# Junior Auditor Section

@app.route('/Junior_Auditor_Dashboard')
def Junior_Auditor_Dashboard():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    junior_audit_plans = fetch_audit_plans_for_junior_manager(email)
    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)


# Pagination
    page = int(request.args.get("page", 1))  # current page from URL
    per_page = 9
    paginated_processes, total_pages, current_page = paginate_processes(
        junior_audit_plans, page, per_page)

    return render_template(
        'JuniorManager.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        total_pages=total_pages,
        current_page=current_page,
        junior_audit_plans=paginated_processes
    )

# Audit Manager announcement
@app.route('/Junior_Auditor_Dashboard_Announcement')
def Junior_Auditor_Dashboard_Announcement():
    email = session.get('email')
    if not email:
        flash("Please log in.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']

    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    # ✅ Reset after viewing
    set_last_seen_announcement_id(email, latest_id)

    page = int(request.args.get("page", 1))
    per_page = 6
    announcements = fetch_all_announcements(account_type)

    paginated_processes, total_pages, current_page = paginate_processes(
        announcements, page, per_page)

    return render_template(
        'JuniorManagerAnnouncement.html',
        user_profile=user_profile,
        announcements=paginated_processes,
        unread_announcement_count=0,
        total_pages=total_pages,
        current_page=current_page
    )

# Audit manager create announcement
@app.route('/Junior_Auditor_Dashboard_create_announcement', methods=['GET', 'POST'])
def Junior_Auditor_Dashboard_create_announcement():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        subject = request.form.get('announcement_subject')
        message = request.form.get('announcement_message')
        audience = request.form.get('user_role')

        if not all([subject, message, audience]):
            flash("All fields are required.", "danger")
        else:
            success = insert_announcement(email, subject, message, audience)
            if success:
                flash("Announcement posted successfully.", "success")
            else:
                flash("Failed to post announcement.", "danger")

        return redirect(url_for('Junior_Auditor_Dashboard_create_announcement'))

    return render_template(
        'JuniorManagerCreateAnnouncement.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )

# Audit Manager settings
@app.route('/Junior_Auditor_Dashboard_Settings', methods=['GET', 'POST'])
def Junior_Auditor_Dashboard_Settings():
    email = session.get('email')
    user_profile = fetch_user_profile(email)
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    # Fetch announcement stats
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)

    if request.method == 'POST':
        form_email = session.get('email')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        update_user_password(form_email, new_password, confirm_password)
        return redirect(url_for('Junior_Auditor_Dashboard_Settings'))

    return render_template(
        'JuniorManagerSettings.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count
    )


# Junior Audit Manager upload document
@app.route('/Junior_Auditor_Dashboard_planning_documents', methods=['GET', 'POST'])
def Junior_Auditor_Dashboard_planning_documents():
    email = session.get('email')
    if not email:
        flash("Please log in to access your dashboard.", "warning")
        return redirect(url_for('login'))

    user_profile = fetch_user_profile(email)
    account_type = user_profile['account_type']
    stats = fetch_announcement_stats(account_type)
    latest_id = stats['latest_id']
    last_seen_id = get_last_seen_announcement_id(email)
    unread_count = max(0, latest_id - last_seen_id)
    sub_folder = fetch_sub_folder_documents()
    sub_folder_counts = fetch_sub_folder_document_counts()

    # Handle form submission
    if request.method == 'POST':
        file = request.files.get('file')
        sub_folder_name = request.form.get('sub_folder_name') or request.form.get('subFolderSelect')
        sub_folder_template = request.form.get('sub_folder_template') or request.form.get('templateSelect')
        document_title = request.form.get('minute_titlet')
        upload_folder = os.path.join(app.root_path, 'static/uploads')  # Change as needed

        os.makedirs(upload_folder, exist_ok=True)  # Ensure upload folder exists

        result = insert_planning_document(
            file=file,
            uploaded_by=email,
            sub_folder_name=sub_folder_name,
            sub_folder_template=sub_folder_template,
            document_title=document_title,
            upload_folder=upload_folder
        )

        if result == "success":
            flash("Document uploaded successfully.", "success")
        elif result == "invalid_file":
            flash("Invalid file type. Only PDF, Excel, or CSV allowed.", "danger")
        else:
            flash("An error occurred while uploading the document.", "danger")

        return redirect(url_for('Audit_Manager_Dashboard_planning_documents'))

    return render_template(
        'JuniorManagerPlanningDocuments.html',
        user_profile=user_profile,
        unread_announcement_count=unread_count,
        sub_folder=sub_folder,
        sub_folder_counts=sub_folder_counts
    )







if __name__ == '__main__':
    app.run(host="127.0.0.1", port=6080, debug=True)