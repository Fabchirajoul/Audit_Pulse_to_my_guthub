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



def send_assigned_audit_plan_notification(recipient_email, link):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_SENDER
        msg['To'] = recipient_email
        msg['Subject'] = 'RE: ASSIGNED AUDIT PLAN'
        
        body = f"""
        Dear {recipient_email}
        
        An audit plan has been assigned to you on the Audit Pulse System.
        Login to your account to have a detail view of the audit plan and the action to be taken
         
        Link: {link}
        
        
        Regards,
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