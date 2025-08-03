
import pyodbc
from db_utils import get_db_connection

import base64

import base64
from db_utils import get_db_connection

def fetch_user_profile(email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT [FullNames], [UserProfilePicture], [account_type]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
            WHERE email = ?
        """, (email,))
        result = cursor.fetchone()
        if result:
            full_name = result[0]
            profile_picture_binary = result[1]
            account_type = result[2]

            if profile_picture_binary:
                profile_picture_base64 = base64.b64encode(profile_picture_binary).decode('utf-8')
                image_data_uri = f"data:image/jpeg;base64,{profile_picture_base64}"
            else:
                image_data_uri = None

            return {
                'full_name': full_name,
                'profile_picture': image_data_uri,
                'account_type': account_type
            }
        return None
    except Exception as e:
        print("Error fetching profile:", e)
        return None
    finally:
        if conn:
            conn.close()

# Fetch senior auditors
def fetch_active_senior_auditors():
    
    senior_auditors = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT [email], [FullNames]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
            WHERE [account_type] = 'Senior Auditor'
              AND [access_permission] = 'Active'
        """)
        rows = cursor.fetchall()
        senior_auditors = [{'email': row[0], 'fullname': row[1]} for row in rows]

    except Exception as e:
        print(f"Error fetching senior auditors: {e}")
    finally:
        if conn:
            conn.close()

    return senior_auditors


def fetch_active_junior_auditors():
    
    junior_auditors = []

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT [email], [FullNames]
            FROM [AuditPlanningDatabase].[dbo].[Audit_Planning_Register]
            WHERE [account_type] = 'Junior Auditor'
              AND [access_permission] = 'Active'
        """)
        rows = cursor.fetchall()
        junior_auditors = [{'email': row[0], 'fullname': row[1]} for row in rows]

    except Exception as e:
        print(f"Error fetching jenior auditors: {e}")
    finally:
        if conn:
            conn.close()

    return junior_auditors




