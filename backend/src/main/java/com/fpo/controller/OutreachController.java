package com.fpo.controller;

import com.fpo.model.Farmer;
import com.fpo.repository.FarmerRepository;
import com.fpo.service.MLIntegrationService; // NEW IMPORT
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/outreach")
public class OutreachController {

    private static final Logger log = LoggerFactory.getLogger(OutreachController.class);
    private final FarmerRepository farmerRepository;
    private final MLIntegrationService mlIntegrationService; // CHANGED FROM TwilioService

    public OutreachController(FarmerRepository farmerRepository, MLIntegrationService mlIntegrationService) {
        this.farmerRepository = farmerRepository;
        this.mlIntegrationService = mlIntegrationService;
    }

    @PostMapping("/trigger")
    public ResponseEntity<Map<String, String>> triggerSurvey(@RequestBody Map<String, String> payload) {
        String phone = payload.get("phoneNumber");
        log.info("Triggering AI WhatsApp outreach for: {}", phone);

        Farmer farmer = farmerRepository.findByPhoneNumber(phone).orElse(null);
        if (farmer == null) {
            log.error("Farmer not found for phone: {}", phone);
            return ResponseEntity.badRequest().body(Map.of("status", "FAILED", "reason", "Farmer not found"));
        }

        try {
            // Get the Enum and convert it to a String for the Python JSON payload
            String languageStr = farmer.getPreferredLanguage() != null ? farmer.getPreferredLanguage().name() : "HINDI";
            String farmerName = farmer.getName();

            // Command the Python AI to generate and send the message!
            Map<String, Object> aiResponse = mlIntegrationService.triggerAIBatchOutreach(
                    farmerName,
                    phone,
                    languageStr,
                    "Kharif 2026"
            );

            log.info("AI Agent Response: {}", aiResponse);
            return ResponseEntity.ok(Map.of("status", "SUCCESS"));

        } catch (Exception e) {
            log.error("Failed to trigger AI message: {}", e.getMessage());
            return ResponseEntity.internalServerError().body(Map.of("status", "FAILED"));
        }
    }
}