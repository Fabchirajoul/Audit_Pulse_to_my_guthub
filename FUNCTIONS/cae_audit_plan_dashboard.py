import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from io import BytesIO
import base64
from db_utils import get_db_connection


def generate_stacked_audit_dashboard_chart():
    conn = get_db_connection()
    query = """
        SELECT [created_at], [Audit_year], [Audit_Department], [Audit_Plan_Audit_Managers]
        FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Create_New_Plan]
        WHERE [created_at] IS NOT NULL
    """
    df = pd.read_sql(query, conn)
    conn.close()

    df['created_at'] = pd.to_datetime(df['created_at'])
    df['Month'] = df['created_at'].dt.strftime('%b')
    df['Year'] = df['created_at'].dt.year

    # Define month order
    month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    df['Month'] = pd.Categorical(df['Month'], categories=month_order, ordered=True)

    # 1. Audit Plans per month (simple count)
    audit_counts = df.groupby('Month', observed=True).size().reindex(month_order).fillna(0).astype(int)

    # 2. Distinct Departments per month
    dept_df = df[['Month', 'Audit_Department']].dropna()
    dept_df['Audit_Department'] = dept_df['Audit_Department'].str.replace('\n', ' ', regex=False).str.replace(' +', ' ', regex=True)
    dept_df = dept_df.assign(
        Department=dept_df['Audit_Department'].str.split(r'\s*\|\|\s*')
    ).explode('Department')
    dept_df['Department'] = dept_df['Department'].str.strip()
    dept_monthly_counts = dept_df.groupby('Month', observed=True)['Department'].nunique().reindex(month_order).fillna(0).astype(int)

    # 3. Distinct Audit Managers per month
    mgr_df = df[['Month', 'Audit_Plan_Audit_Managers']].dropna()
    mgr_df['Audit_Plan_Audit_Managers'] = mgr_df['Audit_Plan_Audit_Managers'].str.replace('\n', ' ', regex=False).str.replace(' +', ' ', regex=True)
    mgr_df = mgr_df.assign(
        Manager=mgr_df['Audit_Plan_Audit_Managers'].str.split(r'\s*\|\|\s*')
    ).explode('Manager')
    mgr_df['Manager'] = mgr_df['Manager'].str.strip()
    mgr_monthly_counts = mgr_df.groupby('Month', observed=True)['Manager'].nunique().reindex(month_order).fillna(0).astype(int)

    # Final combined DataFrame
    combined = pd.DataFrame({
        'Month': month_order,
        'Audit Plans': audit_counts.values,
        'Departments': dept_monthly_counts.values,
        'Audit Managers': mgr_monthly_counts.values
    })

    # ✅ Debug: print counts for verification
    print("\n🔎 Audit Dashboard Data (per Month):\n")
    print(combined.to_string(index=False))

    # Plotting
    fig = Figure(figsize=(12, 6))
    ax = fig.subplots()

    combined.set_index('Month')[['Audit Plans', 'Departments', 'Audit Managers']].plot(
        kind='bar', stacked=True, ax=ax, colormap='tab20c'
    )

    ax.set_title('Stacked Audit Dashboard Overview (per Month)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Count')
    ax.set_xlabel('Month')
    ax.set_xticklabels(month_order, rotation=45)
    ax.grid(axis='y', linestyle='--', alpha=0.6)
    ax.legend(title='Category', loc='upper right')

    # Annotate counts
    for container in ax.containers:
        for bar in container:
            height = bar.get_height()
            if height > 0:
                ax.annotate(f'{int(height)}',
                            (bar.get_x() + bar.get_width() / 2, bar.get_y() + height / 2),
                            ha='center', va='center', fontsize=8, color='white')

    buf = BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", dpi=150)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')

