package com.fpo.controller;

import com.fpo.model.Farmer;
import com.fpo.model.FarmerInteraction;
import com.fpo.repository.FarmerRepository;
import com.fpo.repository.FarmerInteractionRepository;
import com.fpo.service.TwilioService;
import com.fpo.service.WebSocketService;
import com.fpo.service.FarmerService;
import jakarta.persistence.EntityManager;
import jakarta.persistence.PersistenceContext;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.stream.Collectors;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;
import io.swagger.v3.oas.annotations.Operation;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Slf4j
@RestController
@RequestMapping("/api/agents")
@RequiredArgsConstructor
public class AgentController {

    private final FarmerRepository farmerRepository;
    private final FarmerService farmerService;
    private final WebSocketService webSocketService;
    private final FarmerInteractionRepository farmerInteractionRepository;
    private final TwilioService twilioService;

    @PersistenceContext
    private final EntityManager entityManager;

    /**
     * Log agent interaction (Called by Python Agents)
     * Now captures LLM Reasoning, Sentiment, and Language.
     */
    @Transactional
    @PostMapping("/interactions")
    @Operation(summary = "Log AI Interaction", description = "Called by Python agents to record their reasoning and results")
    public ResponseEntity<Map<String, Object>> logInteraction(@RequestBody InteractionRequest request) {
        log.info("Agent {} logging interaction for Farmer {}", request.agentType(), request.farmerId());

        Farmer farmer = farmerRepository.findById(Long.parseLong(request.farmerId()))
                .orElseThrow(() -> new IllegalArgumentException("Farmer not found"));

        FarmerInteraction interaction = new FarmerInteraction();
        interaction.setFarmer(farmer);
        interaction.setConversationId(request.conversationId());
        interaction.setInteractionType(request.interactionType());
        interaction.setChannel(request.channel());
        interaction.setDirection(request.direction());
        interaction.setAgentMessage(request.agentMessage());
        interaction.setFarmerResponse(request.farmerResponse());
        interaction.setAgentId(request.agentId());
        interaction.setAgentType(request.agentType());
        interaction.setLanguageUsed(request.language());
        interaction.setFarmerResponded(request.farmerResponse() != null);

        // NEW: Capture the 'Why' behind the AI's decision
        interaction.setAgentExplanation(request.explanation());

        farmerInteractionRepository.save(interaction);

        // Notify Dashboard with metadata including Language and Sentiment
        webSocketService.broadcastAgentActivity(
                WebSocketService.AgentActivityMessage.withMetadata(
                        request.agentId(),
                        request.agentType(),
                        request.interactionType().name(),
                        request.farmerId(),
                        farmer.getName(),
                        Map.of(
                                "language", request.language(),
                                "sentiment", request.sentiment() != null ? request.sentiment() : "NEUTRAL"
                        )
                )
        );

        return ResponseEntity.status(HttpStatus.CREATED).body(Map.of("success", true, "id", interaction.getId()));
    }

    /**
     * Trigger Bulk Outreach Campaign
     */
    @Transactional
    @PostMapping("/send-bulk-survey")
    public ResponseEntity<?> sendBulkSurvey(@RequestBody BulkSurveyRequest request) {
        log.info("Triggering bulk {} survey for {} farmers", request.season(), request.farmerIds().size());

        for (Long farmerId : request.farmerIds()) {
            Farmer farmer = farmerRepository.findById(farmerId).orElse(null);
            if (farmer == null) continue;

            String conversationId = UUID.randomUUID().toString();

            // 1. Send the Message
            twilioService.sendSurveyMessage(farmer.getPhoneNumber(), request.season(), request.year(), farmer.getPreferredLanguage());

            // 2. Log Interaction
            FarmerInteraction interaction = new FarmerInteraction();
            interaction.setFarmer(farmer);
            interaction.setAgentType("OUTREACH_AGENT");
            interaction.setInteractionType(FarmerInteraction.InteractionType.SURVEY_OUTREACH);
            interaction.setDirection(FarmerInteraction.Direction.OUTBOUND);
            interaction.setConversationId(conversationId);
            farmerInteractionRepository.save(interaction);

            // 3. Update Farmer state so next inbound message is treated as a Survey Response
            farmerService.updateConversationState(farmerId, "SURVEY_SENT", conversationId);
        }

        return ResponseEntity.ok(Map.of("status", "SUCCESS", "count", request.farmerIds().size()));
    }

    /**
     * Activity Feed for Dashboard
     */
    @GetMapping("/activity")
    public ResponseEntity<List<Map<String, Object>>> getActivityFeed(@RequestParam(defaultValue = "50") int limit) {
        log.info("GET /api/agents/activity - Fetching last {}", limit);
        List<FarmerInteraction> interactions = farmerInteractionRepository.findRecentInteractions(limit);

        List<Map<String, Object>> feed = interactions.stream().map(i -> {
            Map<String, Object> map = new HashMap<>();
            map.put("agentType", i.getAgentType() != null ? i.getAgentType().toUpperCase() : "UNKNOWN");
            map.put("farmerName", i.getFarmer().getName());
            map.put("action", mapInteractionToFrontendAction(i));
            map.put("timestamp", i.getCreatedAt());
            map.put("language", i.getLanguageUsed());

            Map<String, String> metadata = new HashMap<>();
            metadata.put("channel", i.getChannel().name());
            metadata.put("conversationId", i.getConversationId());
            map.put("metadata", metadata);

            return map;
        }).collect(Collectors.toList());

        return ResponseEntity.ok(feed);
    }

    private String mapInteractionToFrontendAction(FarmerInteraction i) {
        if (i.getDirection() == FarmerInteraction.Direction.INBOUND) {
            return "RECEIVED_RESPONSE";
        }
        return switch (i.getInteractionType()) {
            case SURVEY_OUTREACH -> "SENT_MESSAGE";
            case ADVISORY -> "SENT_ADVISORY";
            case PROCUREMENT_UPDATE -> "GENERATED_ORDER";
            case ANOMALY_ALERT -> "ALERTED_ADMIN";
            default -> "SENT_MESSAGE";
        };
    }

    // DTOs
    public record InteractionRequest(
            String agentId, String agentType, String farmerId, String conversationId,
            FarmerInteraction.InteractionType interactionType,
            FarmerInteraction.CommunicationChannel channel,
            FarmerInteraction.Direction direction,
            String agentMessage, String farmerResponse,
            String language, String explanation, String sentiment
    ) {}

    public record BulkSurveyRequest(List<Long> farmerIds, String season, String year) {}
}