package com.fpo.controller;

import com.fpo.service.ForecastingAgentService;
import com.fpo.service.FarmerService;
import com.fpo.model.Farmer;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;
import java.util.Optional;

/**
 * Entry point for all incoming WhatsApp communication.
 * Connects the Twilio Webhook to the Multi-Agent Intelligent Layer.
 */
@RestController
@RequestMapping("/api/webhooks/whatsapp")
@RequiredArgsConstructor
@Slf4j
public class WhatsAppWebhookController {

    private final ForecastingAgentService forecastingAgentService;
    private final FarmerService farmerService;

    /**
     * Handles incoming messages from Twilio WhatsApp Sandbox/API.
     * Consumes application/x-www-form-urlencoded as sent by Twilio.
     * CRITICAL FIX: Added 'produces = MediaType.APPLICATION_XML_VALUE' so Twilio stays quiet!
     */
    @PostMapping(consumes = MediaType.APPLICATION_FORM_URLENCODED_VALUE, produces = MediaType.APPLICATION_XML_VALUE)
    public ResponseEntity<String> handleIncomingWhatsApp(@RequestParam Map<String, String> formData) {
        // 1. Extract raw data from Twilio payload
        String from = formData.get("From");
        String body = formData.get("Body");
        String messageId = formData.get("MessageSid");

        // NEW: Extract Media Data for Voice Support
        String mediaUrl = formData.get("MediaUrl0");
        String mediaType = formData.get("MediaContentType0");

        if (from == null) {
            log.warn("Received empty or malformed WhatsApp webhook payload");
            return ResponseEntity.badRequest().build();
        }

        // Fix: Spring's @RequestParam URL-decodes the '+' into a space (' '). Restore it.
        String phoneNumber = from.replace("whatsapp:", "").trim();
        if (phoneNumber.startsWith(" ")) {
             phoneNumber = "+" + phoneNumber.substring(1);
        } else if (!phoneNumber.startsWith("+")) {
             phoneNumber = "+" + phoneNumber; // Failsafe
        }

        // 2. Determine if this is a Voice Note or an Image
        boolean isAudio = (mediaType != null && mediaType.contains("audio"));
        boolean isImage = (mediaType != null && mediaType.contains("image"));

        // If it's audio or image, we pass the mediaUrl as the content to be processed by Python
        String messageContent = (isAudio || isImage) ? mediaUrl : body;

        log.info("Incoming WhatsApp from {}. Audio: {}, Image: {}, Content: {}",
                phoneNumber, isAudio, isImage, (isAudio || isImage) ? "MediaURL" : messageContent);

        try {
            Optional<Farmer> farmerOpt = farmerService.getFarmerByPhoneNumber(phoneNumber);
            if (farmerOpt.isPresent()) {
                // 3. Trigger Workflow with the new isAudio and isImage flags
                forecastingAgentService.processIncomingMessage(phoneNumber, messageContent, isAudio, isImage, mediaUrl);

                log.info("Message {} successfully routed to ForecastingAgentService", messageId);
            } else {
                log.warn("Unregistered number: {}. Intent parsing skipped.", phoneNumber);
            }

            return ResponseEntity.ok("<Response></Response>");
        } catch (Exception e) {
            log.error("Error processing WhatsApp webhook: {}", e.getMessage());
            return ResponseEntity.internalServerError().body("<Response></Response>");
        }
    }

    /**
     * Optional: Status Callback endpoint to track message delivery
     */
    @PostMapping("/status")
    public ResponseEntity<Void> handleMessageStatus(@RequestParam Map<String, String> statusData) {
        String messageId = statusData.get("MessageSid");
        String status = statusData.get("SmsStatus");
        log.debug("Message ID: {} status updated to: {}", messageId, status);
        return ResponseEntity.ok().build();
    }
}