
import pyodbc
from db_utils import get_db_connection



def fetch_user_by_email(email):
    conn = None
    try:
        conn = get_db_connection()
       
        cursor = conn.cursor()
        query = '''
            SELECT email, password, account_type, access_permission
            FROM Audit_Planning_Login
            WHERE email = ?
        '''
        cursor.execute(query, (email,))
        user = cursor.fetchone()
        return user
    except pyodbc.Error as e:
        print(f"DB Error in fetch_user_by_email: {e}")
        return None
    finally:
        if conn:
            conn.close()
