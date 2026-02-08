from flask import current_app

def send_sms(phone_number, message):
    # In production, use Twilio or another SMS service
    if current_app.config.get('TWILIO_ACCOUNT_SID'):
        # Real SMS sending implementation
        from twilio.rest import Client
        
        try:
            client = Client(
                current_app.config['TWILIO_ACCOUNT_SID'],
                current_app.config['TWILIO_AUTH_TOKEN']
            )
            
            message = client.messages.create(
                body=message,
                from_=current_app.config['TWILIO_PHONE_NUMBER'],
                to=phone_number
            )
            
            return True
        except Exception as e:
            current_app.logger.error(f"SMS sending failed: {e}")
            return False
    else:
        # Simulated SMS sending for development
        print(f"SMS sent to: {phone_number}")
        print(f"Message: {message}")
        return True