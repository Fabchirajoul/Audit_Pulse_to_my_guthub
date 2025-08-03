import pyodbc
from db_utils import get_db_connection
from datetime import datetime



# Create announcement
def insert_announcement(email, subject, message, audience):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO [Audit_Planning_Announcement] (
                created_at,
                created_by,
                AnnouncementMessage,
                AnnouncementSubject,
                announcement_target_audience
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now(),
            email,
            message,
            subject,
            audience
        ))

        conn.commit()
        return True

    except Exception as e:
        print(f"Error inserting announcement: {e}")
        return False

    finally:
        if conn:
            conn.close()



# fetch all announcements
def fetch_all_announcements(account_type):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT 
                a.id,
                a.created_at,
                a.created_by,
                a.AnnouncementMessage,
                a.AnnouncementSubject,
                a.announcement_target_audience,
                l.account_type
            FROM Audit_Planning_Announcement AS a
            LEFT JOIN Audit_Planning_Login AS l
                ON a.created_by = l.email
            WHERE a.announcement_target_audience = ? OR a.announcement_target_audience = 'All Users'
            ORDER BY a.created_at DESC
        """, (account_type,))

        rows = cursor.fetchall()
        if not rows:
            return []

        columns = [desc[0] for desc in cursor.description]
        announcements = []
        for row in rows:
            announcement = dict(zip(columns, row))
            creator_role = announcement['account_type'] if announcement['account_type'] else 'Unknown'
            created_date = announcement['created_at'].strftime('%d %B %Y')
            announcement['posted_info'] = f"Posted by {creator_role} · {created_date}"
            announcements.append(announcement)

        return announcements

    except Exception as e:
        print(f"Error fetching announcements: {e}")
        return []

    finally:
        if conn:
            conn.close()



# Announcement function count
def fetch_announcement_stats(account_type):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*) AS total_count, MAX(id) AS latest_id
            FROM Audit_Planning_Announcement
            WHERE announcement_target_audience = ? OR announcement_target_audience = 'All Users'
        """, (account_type,))
        
        result = cursor.fetchone()
        return {'total_count': result[0], 'latest_id': result[1] or 0}

    except Exception as e:
        print(f"Error fetching announcement stats: {e}")
        return {'total_count': 0, 'latest_id': 0}

    finally:
        if conn:
            conn.close()


def get_last_seen_announcement_id(email):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT last_seen_announcement_id
            FROM Audit_Planning_Login
            WHERE email = ?
        """, (email,))
        result = cursor.fetchone()
        return result[0] if result and result[0] is not None else 0
    except Exception as e:
        print(f"Error getting last seen announcement id: {e}")
        return 0
    finally:
        if conn:
            conn.close()

def set_last_seen_announcement_id(email, announcement_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE Audit_Planning_Login
            SET last_seen_announcement_id = ?
            WHERE email = ?
        """, (announcement_id, email))
        conn.commit()
    except Exception as e:
        print(f"Error updating last seen announcement id: {e}")
    finally:
        if conn:
            conn.close()
