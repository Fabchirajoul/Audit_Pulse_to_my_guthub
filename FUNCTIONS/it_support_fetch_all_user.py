import pyodbc
from db_utils import get_db_connection


def fetch_all_user_accounts():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                login.id,
                login.email,
                login.password,
                login.account_type,
                login.access_permission,
                register.FullNames,
                register.UserRoles,
                register.UserProfilePicture,
                register.created_at
            FROM Audit_Planning_Login AS login
            JOIN Audit_Planning_Register AS register
                ON login.email = register.email
            ORDER BY register.created_at DESC
        """)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        users = []
        for row in rows:
            user = dict(zip(columns, row))

            # Convert access_permission to readable label
            user['access_label'] = 'Active' if user['access_permission'] == '1' else 'Inactive'

            # Convert profile picture to base64 string if available
            if user['UserProfilePicture']:
                import base64
                user['profile_picture'] = 'data:image/jpeg;base64,' + base64.b64encode(user['UserProfilePicture']).decode('utf-8')
            else:
                user['profile_picture'] = '/IMAGES/profile1.jpg'  # fallback/default image

            users.append(user)

        return users

    except Exception as e:
        print(f"Error fetching users: {e}")
        return []

    finally:
        if conn:
            conn.close()

