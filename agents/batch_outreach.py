import requests
import logging
import time
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Correct URLs: Spring Boot context-path is /api
# FarmerController maps to /api/farmers  ->  localhost:8080/api/farmers
# OutreachController maps to /outreach   ->  localhost:8080/api/outreach/trigger
BACKEND_BASE = os.getenv("BACKEND_HOST", "http://localhost:8080")
BACKEND_FARMER_URL = f"{BACKEND_BASE}/api/api/farmers"
OUTREACH_TRIGGER_URL = f"{BACKEND_BASE}/api/outreach/trigger"

def trigger_batch_survey():
    logging.info("Starting FPO Batch Survey Outreach for Kharif 2026 (Limit: 3 Farmers)...")

    try:
        # 1. Fetch all farmers from your Java Database
        response = requests.get(BACKEND_FARMER_URL)
        if response.status_code != 200:
            logging.error(f"Failed to fetch farmers from database. Status: {response.status_code}")
            return

        all_farmers = response.json()
        target_farmers = all_farmers[:3]

        logging.info(f"Found {len(all_farmers)} total farmers. Initiating outreach to the first {len(target_farmers)}...")

        # 2. Trigger the Outreach Agent for each targeted farmer
        for index, farmer in enumerate(target_farmers, start=1):
            phone = farmer.get("phoneNumber")
            name = farmer.get("name", "Unknown Farmer")

            # UPDATE 2: Try to get their preferred language from the DB, default to "Hindi" if missing
            preferred_language = farmer.get("preferredLanguage", "Hindi")

            if not phone:
                logging.warning(f"Skipping Farmer {name} - No phone number found.")
                continue

            logging.info(f"[{index}/3] Triggering Outreach Agent for {name} ({phone}) in {preferred_language}...")

            # UPDATE 3: Add the language to the payload so the Outreach Agent knows how to greet them
            payload = {
                "phoneNumber": phone,
                "campaignType": "KHARIF_2026_SURVEY",
                "language": preferred_language
            }

            try:
                trigger_response = requests.post(OUTREACH_TRIGGER_URL, json=payload)
                if trigger_response.status_code in [200, 201, 202]:
                    logging.info(f"  -> Successfully triggered WhatsApp dispatch to {name}")
                else:
                    logging.error(f"  -> Failed to trigger {name}. Endpoint returned: {trigger_response.status_code}")
            except requests.exceptions.RequestException as e:
                logging.error(f"  -> Connection error while triggering {name}: {e}")

            # 3-second pause to completely avoid Twilio/Gemini rate limit throttling
            time.sleep(3)

        logging.info("✅ Batch outreach triggered successfully.")

    except Exception as e:
        logging.error(f"Batch Outreach Failed: {e}")

if __name__ == "__main__":
    trigger_batch_survey()