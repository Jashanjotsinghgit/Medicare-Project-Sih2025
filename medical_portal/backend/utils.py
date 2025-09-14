import os
import random
import re
from twilio.rest import Client
# Your Account SID and Auth Token from twilio.com/console
# It's best practice to use environment variables for these credentials.
# Replace the placeholder values with your actual credentials.
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "AC376ac3aae5e5176d17dcea7a6a697d52")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "1605a01775214cc29ebf281ff07fa589")

# Your Twilio phone number (must be in E.164 format)
# E.164 format: a '+' sign, country code, and subscriber number
TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER", "+16674463202")

def otp_forward(phone_number: str) -> tuple[bool, str]:
    """
    Validates a phone number and sends a 6-digit OTP using the Twilio API.

    Args:
        phone_number: The recipient's phone number in E.164 format (e.g., '+12345678900').

    Returns:
        A tuple containing a boolean success indicator and a message string.
        (True, "Message SID") if successful.
        (False, "Error message") if validation or sending fails.
    """
    # Step 1: Basic phone number validation using a regular expression
    # This regex is a simple check for E.164 format. For a more robust solution,
    # consider using a library like `phonenumbers`.
    e164_regex = r"^\+?[1-9]\d{1,14}$"
    if not re.match(e164_regex, phone_number):
        return False, "Invalid phone number format. Please use E.164 format (e.g., +12345678900)."

    try:
        # Step 2: Generate a 6-digit numeric OTP
        otp = random.randint(100000, 999999)
        otp_message = f"Your one-time password (OTP) is: {otp}"
        
        # In a real-world application, you would save this OTP to a database
        # with an expiry time, associated with the phone number, for verification.
        print(f"Generated OTP for {phone_number}: {otp}")
        phone_number = '+91'+phone_number
        # Step 3: Initialize the Twilio client and send the SMS
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=otp_message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone_number
        )

        return True, message.sid, otp

    except Exception as e:
        print(f"An error occurred: {e}")
        return False, f"Failed to send OTP: {e}"
    