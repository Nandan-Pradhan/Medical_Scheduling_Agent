import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import os
from flask import current_app

def send_email(to_email, subject, body, attachment_path=None):
    # In production, use actual email configuration
    if current_app.config.get('MAIL_SERVER'):
        # Real email sending implementation
        msg = MIMEMultipart()
        msg['From'] = current_app.config['MAIL_USERNAME']
        msg['To'] = to_email
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'plain'))
        
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
            part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
            msg.attach(part)
        
        try:
            server = smtplib.SMTP(current_app.config['MAIL_SERVER'], current_app.config['MAIL_PORT'])
            server.starttls()
            server.login(current_app.config['MAIL_USERNAME'], current_app.config['MAIL_PASSWORD'])
            server.send_message(msg)
            server.quit()
            return True
        except Exception as e:
            current_app.logger.error(f"Email sending failed: {e}")
            return False
    else:
        # Simulated email sending for development
        print(f"Email sent to: {to_email}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        if attachment_path:
            print(f"Attachment: {attachment_path}")
        return True