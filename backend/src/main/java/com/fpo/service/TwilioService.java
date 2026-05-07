package com.fpo.service;

import com.fpo.model.Farmer;
import com.twilio.Twilio;
import com.twilio.rest.api.v2010.account.Message;
import com.twilio.type.PhoneNumber;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import jakarta.annotation.PostConstruct;

/**
 * Intelligent Communication Service
 * Handles the delivery of SMS and WhatsApp messages for the Multi-Agent system.
 * Optimized for UTF-8 regional languages and emoji-rich formatting.
 */
@Service
@Slf4j
public class TwilioService {

    @Value("${fpo.twilio.account-sid}")
    private String accountSid;

    @Value("${fpo.twilio.auth-token}")
    private String authToken;

    @Value("${fpo.twilio.whatsapp-number}")
    private String whatsappNumber;

    @Value("${fpo.twilio.sms-number}")
    private String smsNumber;

    private boolean initialized = false;

    /**
     * Initialize Twilio SDK on startup
     */
    @PostConstruct
    public void init() {
        try {
            Twilio.init(accountSid, authToken);
            this.initialized = true;
            log.info("Twilio Communication Service initialized successfully");
        } catch (Exception e) {
            log.error("Failed to initialize Twilio: check your SID and Token");
        }
    }

    /**
     * Send an intelligent WhatsApp message.
     * Supports regional scripts (UTF-8) and emojis for demand receipts.
     */
    public String sendWhatsApp(String toNumber, String messageBody) {
        if (!initialized) init();
        try {
            // Clean the 'From' number: Remove 'whatsapp:' if it exists, then re-add correctly
            String cleanFrom = whatsappNumber.replace("whatsapp:", "").trim();
            String formattedFrom = "whatsapp:" + cleanFrom;

            // Clean the 'To' number using your existing helper
            String formattedTo = "whatsapp:" + formatToE164(toNumber);

            log.info("Final Twilio Dispatch - From: {} To: {}", formattedFrom, formattedTo);

            Message message = Message.creator(
                    new PhoneNumber(formattedTo),
                    new PhoneNumber(formattedFrom),
                    messageBody
            ).create();

            log.info("WhatsApp SID generated: {}", message.getSid());
            return message.getSid();
        } catch (Exception e) {
            log.error("Twilio Error: {}. Ensure your 'From' number {} matches your Sandbox exactly.",
                    e.getMessage(), whatsappNumber);
            return null;
        }
    }

    /**
     * Send a standard SMS.
     * Use as a fallback if WhatsApp is unavailable for the farmer.
     */
    public String sendSMS(String toNumber, String messageBody) {
        if (!initialized) init();

        try {
            Message message = Message.creator(
                    new PhoneNumber(formatToE164(toNumber)),
                    new PhoneNumber(smsNumber),
                    messageBody
            ).create();

            log.info("SMS delivered to {}. SID: {}", toNumber, message.getSid());
            return message.getSid();
        } catch (Exception e) {
            log.error("Twilio SMS delivery failure for {}: {}", toNumber, e.getMessage());
            return null;
        }
    }

    /**
     * Initial survey trigger to kickstart the Agentic workflow.
     * The actual translation is handled by the Outreach Agent, but this template
     * serves as the first proactive touchpoint.
     */
    public void sendSurveyMessage(String toNumber, String season, String year, Farmer.Language language) {
        // Template logic: Ideally, the OutreachAgent (Python) provides this via API,
        // but we keep a structured fallback here.
        String greeting = (language == Farmer.Language.HINDI) ? "नमस्ते! " : "Hello! ";
        String body = greeting + String.format(
                "We are collecting demand for the %s %s season to get you bulk discounts on seeds and fertilizer. " +
                        "What do you plan to plant this year?", season, year);

        sendWhatsApp(toNumber, body);
        log.info("Proactive survey trigger sent to {} in {}", toNumber, language);
    }

    /**
     * Helper to ensure the phone number follows +[country_code][number] format.
     */
    private String formatToE164(String number) {
        String cleanNumber = number.replaceAll("[^0-9]", "");
        if (cleanNumber.startsWith("91") && cleanNumber.length() == 12) {
            return "+" + cleanNumber;
        } else if (cleanNumber.length() == 10) {
            return "+91" + cleanNumber; // Defaulting to India if country code is missing
        }
        return number.startsWith("+") ? number : "+" + number;
    }
}