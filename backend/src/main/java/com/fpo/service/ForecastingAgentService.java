package com.fpo.service;

import com.fpo.model.Farmer;
import com.fpo.model.FarmerInteraction;
import com.fpo.repository.FarmerInteractionRepository;
import com.fpo.repository.FarmerRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.client.RestTemplate;
import java.time.Year;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

@Service
public class ForecastingAgentService {
    private static final Logger log = LoggerFactory.getLogger(ForecastingAgentService.class);

    private final FarmerRepository farmerRepository;
    private final FarmerInteractionRepository interactionRepository;
    private final RestTemplate restTemplate;

    @Value("${fpo.ml-service.base-url:http://localhost:8001}")
    private String mlApiUrl;

    public ForecastingAgentService(FarmerRepository farmerRepository,
                                   FarmerInteractionRepository interactionRepository) {
        this.farmerRepository = farmerRepository;
        this.interactionRepository = interactionRepository;
        this.restTemplate = new RestTemplate();
    }

    @Transactional
    public void processIncomingMessage(String phoneNumber, String message, boolean isAudio, boolean isImage, String imageUrl) {
        log.info("Processing intelligent handoff for: {}", phoneNumber);

        // 1. Fetch Farmer Context
        Farmer farmer = farmerRepository.findByPhoneNumber(phoneNumber)
                .orElseThrow(() -> new RuntimeException("Farmer not found for phone: " + phoneNumber));

        // 2. Prepare Intelligent Context
        String language = (farmer.getPreferredLanguage() != null) ? farmer.getPreferredLanguage().name() : "HINDI";
        String soilType = (farmer.getSoilType() != null) ? farmer.getSoilType() : "General";
        String conversationId = (farmer.getLastConversationId() != null) ?
                farmer.getLastConversationId() : UUID.randomUUID().toString();

        // 3. Save Interaction Memory (Crucial: Set Channel to avoid Validation Error)
        FarmerInteraction interaction = new FarmerInteraction();
        interaction.setFarmer(farmer);
        interaction.setConversationId(conversationId);
        interaction.setInteractionType(determineInteractionType(farmer.getCurrentConversationState()));
        interaction.setDirection(FarmerInteraction.Direction.INBOUND);
        interaction.setFarmerResponse(message);
        interaction.setLanguageUsed(language);
        interaction.setChannel(FarmerInteraction.CommunicationChannel.WHATSAPP);

        interactionRepository.save(interaction);

        try {
            // 4. Call Python Agent Coordinator
            String coordinatorUrl = mlApiUrl + "/api/agents/coordinator/inbound";

            Map<String, Object> payload = new HashMap<>();
            payload.put("farmer_id", farmer.getId());
            payload.put("farmer_name", farmer.getName());
            payload.put("phone_number", phoneNumber);
            payload.put("message_text", message);
            payload.put("language", language);
            payload.put("soil_type", soilType);
            payload.put("season", "KHARIF");
            payload.put("year", Year.now().getValue());
            payload.put("conversation_id", conversationId);
            payload.put("is_audio", isAudio);
            payload.put("is_image", isImage);
            if (isImage) {
                payload.put("image_url", imageUrl);
            }

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            headers.set("X-API-Key", "backend-key-67890"); // Authenticates with FastAPI

            HttpEntity<Map<String, Object>> request = new HttpEntity<>(payload, headers);

            log.info("Sending message to Python LLM Layer for reasoning...");
            ResponseEntity<Map> response = restTemplate.postForEntity(coordinatorUrl, request, Map.class);

            // 5. Update Farmer State based on AI Decision
            if (response.getStatusCode() == HttpStatus.OK && response.getBody() != null) {
                String status = (String) response.getBody().get("status");
                farmer.setCurrentConversationState(status);
                farmer.setLastConversationId(conversationId);
                farmerRepository.save(farmer);
            }
        } catch (Exception e) {
            log.error("AI Layer Error: {}. Ensure FastAPI is running on {}", e.getMessage(), mlApiUrl);
        }
    }

    private FarmerInteraction.InteractionType determineInteractionType(String state) {
        if ("SURVEY_PENDING".equals(state)) return FarmerInteraction.InteractionType.SURVEY_OUTREACH;
        if ("ADVISORY_ACTIVE".equals(state)) return FarmerInteraction.InteractionType.ADVISORY;
        return FarmerInteraction.InteractionType.GENERAL_INQUIRY;
    }
}