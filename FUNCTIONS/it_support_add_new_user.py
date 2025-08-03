import pyodbc
from db_utils import get_db_connection
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import string
import random
from flask import flash




SMTP_SERVER = 'smtp.gmail.com'  # Update based on your email provider
SMTP_PORT = 587
EMAIL_SENDER = 'lads22359@gmail.com'
EMAIL_PASSWORD = 'udoc jpes dnof azku' 


link = 'http://127.0.0.1:6080'



# Generate password
def generate_random_password(length=8):

    all_chars = string.ascii_letters + string.digits + string.punctuation


    return ''.join(random.choices(all_chars, k=length))



def insert_new_user(full_name, user_email, user_role, account_status, profile_picture, created_by, created_at):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if user already exists
        cursor.execute("SELECT id FROM Audit_Planning_Register WHERE email = ?", (user_email,))
        if cursor.fetchone():
            flash("A user with this email already exists.", "warning")
            return False

        # Generate password
        generated_password = generate_random_password()

        # Read image bytes
        image_bytes = profile_picture.read() if profile_picture else None

        # Insert into Audit_Planning_Register
        cursor.execute("""
            INSERT INTO Audit_Planning_Register (
                email, password, FullNames, UserRoles, account_type,
                UserProfilePicture, access_permission, created_at, created_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_email, generated_password, full_name, user_role, user_role,
            image_bytes, account_status, created_at, created_by
        ))

        # Insert into Audit_Planning_Login
        cursor.execute("""
            INSERT INTO Audit_Planning_Login (
                email, password, account_type, access_permission
            ) VALUES (?, ?, ?, ?)
        """, (
            user_email, generated_password, user_role, '1'
        ))

        conn.commit()
        flash("New user added and login access created successfully!", "success")

        send_email_password(user_email, generated_password)
        return True

    except Exception as e:
        flash(f"An error occurred while adding the user: {str(e)}", "danger")
        return False

    finally:
        if conn:
            conn.close()




def send_email_password(recipient_email, password):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_SENDER
        msg['To'] = recipient_email
        msg['Subject'] = 'SYSTEM GENERATED PASSWORD'
        
        body = f"""
        Dear {recipient_email}
        
        Your Password is: {password}
        
        Be mindful that this is a system generated password and be adviced to change once you are inside the Pulse Audit System.
        
        Regards,
        IT Support,
        Audit Pulse
        
        """
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, recipient_email, msg.as_string())
        server.quit()
        
        print(f"Password sent to {recipient_email}")
    except Exception as e:
        print(f"Error sending Password email: {e}")