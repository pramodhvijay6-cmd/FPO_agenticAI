import os
from twilio.rest import Client

account_sid = 'ACf27a51d89bf6fc06af5b9ba0395adbd0'
auth_token = 'c7036860266d686722930f4a7a1f474e'

client = Client(account_sid, auth_token)

try:
    print("Fetching recent inbound messages from your number (+919966899927)...")
    messages = client.messages.list(from_='whatsapp:+919966899927', limit=5)
    
    if not messages:
        print("NO MESSAGES FOUND from your number to this Twilio account.")
        print("This means Twilio never received your join code on this specific account (SID: ACf27...).")
    else:
        for msg in messages:
            print(f"Date: {msg.date_sent}")
            print(f"Body: {msg.body}")
            print(f"Status: {msg.status}")
            print("-" * 40)
            
except Exception as e:
    print(f"Error: {e}")
