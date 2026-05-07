import os
from twilio.rest import Client

account_sid = 'ACf27a51d89bf6fc06af5b9ba0395adbd0'
auth_token = 'c7036860266d686722930f4a7a1f474e'

client = Client(account_sid, auth_token)

sids = [
    'SMdc6479822a205d7a8f53607916fab94c', 
    'SM25c2a6654d8053ebe5c2ff8389e51439', 
    'SMde9ca144d8a4731c138d03ca9ded1d58'
]

for sid in sids:
    try:
        msg = client.messages(sid).fetch()
        print(f"SID: {sid}")
        print(f"To: {msg.to}")
        print(f"Status: {msg.status}")
        print(f"Error Code: {msg.error_code}")
        print(f"Error Message: {msg.error_message}")
        print("-" * 40)
    except Exception as e:
        print(f"Error fetching SID {sid}: {e}")
