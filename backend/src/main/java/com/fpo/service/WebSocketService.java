package com.fpo.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.Map;
import java.util.UUID;

/**
 * Intelligent WebSocket Service for real-time FPO monitoring.
 * Broadcasts agent reasoning, multilingual interactions, and fraud alerts to the dashboard.
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class WebSocketService {

    private final SimpMessagingTemplate messagingTemplate;
    private final ObjectMapper objectMapper;

    /**
     * Broadcast agent activity to all connected clients.
     * Updated to track LLM reasoning and regional language use.
     * Topic: /topic/agent-activity
     */
    public void broadcastAgentActivity(AgentActivityMessage message) {
        log.info("WS Broadcast [Agent Activity]: {} performing {} for Farmer {}",
                message.agentType(), message.action(), message.farmerName());
        messagingTemplate.convertAndSend("/topic/agent-activity", message);
    }

    /**
     * Broadcast new crop demand submission.
     * Topic: /topic/demands
     */
    public void broadcastNewDemand(DemandUpdateMessage message) {
        log.debug("WS Broadcast [Demand]: Farmer {} submitted {}", message.farmerName(), message.cropType());
        messagingTemplate.convertAndSend("/topic/demands", message);
    }

    /**
     * Broadcast procurement order status changes.
     * Topic: /topic/procurement
     */
    public void broadcastProcurementUpdate(ProcurementUpdateMessage message) {
        log.debug("WS Broadcast [Procurement]: Order {} status: {}", message.orderNumber(), message.status());
        messagingTemplate.convertAndSend("/topic/procurement", message);
    }

    /**
     * Send personalized notification to a specific admin user.
     * Topic: /user/{userId}/queue/notifications
     */
    public void sendUserNotification(String userId, NotificationMessage message) {
        messagingTemplate.convertAndSendToUser(userId, "/queue/notifications", message);
    }

    /**
     * Broadcast general system notification (e.g., Anomaly Alerts).
     * Topic: /topic/notifications
     */
    public void broadcastSystemNotification(NotificationMessage message) {
        messagingTemplate.convertAndSend("/topic/notifications", message);
    }

    // --- Message DTOs (Records) ---

    public record AgentActivityMessage(
            String agentId,
            String agentType,
            String action,
            String farmerId,
            String farmerName,
            Map<String, Object> metadata, // Contains sentiment, language, explanation
            LocalDateTime timestamp
    ) {
        public static AgentActivityMessage withMetadata(String agentId, String agentType, String action,
                                                        String farmerId, String farmerName, Map<String, Object> metadata) {
            return new AgentActivityMessage(agentId, agentType, action, farmerId, farmerName, metadata, LocalDateTime.now());
        }
    }

    public record DemandUpdateMessage(
            Long demandId, Long farmerId, String farmerName, String cropType,
            String season, Integer year, String status, LocalDateTime timestamp
    ) {
        public static DemandUpdateMessage create(Long dId, Long fId, String fName, String crop, String s, Integer y, String st) {
            return new DemandUpdateMessage(dId, fId, fName, crop, s, y, st, LocalDateTime.now());
        }
    }

    public record ProcurementUpdateMessage(
            Long orderId, String orderNumber, Long fpoId, String fpoName, String season,
            Integer year, String status, Integer totalFarmers, String updateType, LocalDateTime timestamp
    ) {
        public static ProcurementUpdateMessage create(Long id, String num, Long fpo, String name, String s, Integer y,
                                                      String st, Integer total, String type) {
            return new ProcurementUpdateMessage(id, num, fpo, name, s, y, st, total, type, LocalDateTime.now());
        }
    }

    public record NotificationMessage(
            String id, String title, String message, String type, String severity,
            Map<String, Object> data, LocalDateTime timestamp
    ) {
        public static NotificationMessage warning(String title, String message, Map<String, Object> data) {
            return new NotificationMessage(UUID.randomUUID().toString(), title, message, "WARNING", "MEDIUM", data, LocalDateTime.now());
        }
        public static NotificationMessage info(String title, String message) {
            return new NotificationMessage(UUID.randomUUID().toString(), title, message, "INFO", "LOW", Map.of(), LocalDateTime.now());
        }
    }

    // --- Intelligent Utility Methods for Common Scenarios ---

    /**
     * Notifies the dashboard when an agent is processing a regional language message.
     */
    public void notifyAgentProcessing(String agentId, String agentType, String farmerId, String farmerName, String language) {
        broadcastAgentActivity(AgentActivityMessage.withMetadata(
                agentId, agentType, "PROCESSING_LLM", farmerId, farmerName,
                Map.of("language", language, "step", "intent_parsing")
        ));
    }

    /**
     * Alerts the admin if the Anomaly Agent flags a demand.
     */
    public void notifyAnomalyAlert(Long farmerId, String farmerName, String type, String details) {
        broadcastSystemNotification(NotificationMessage.warning(
                "Fraud/Anomaly Alert",
                "Farmer " + farmerName + " flagged for: " + type,
                Map.of("farmerId", farmerId, "details", details)
        ));
    }

    public void notifyDemandValidated(Long demandId, Long farmerId, String farmerName, String crop, String season, Integer year) {
        broadcastNewDemand(DemandUpdateMessage.create(demandId, farmerId, farmerName, crop, season, year, "VALIDATED"));
    }

    public void notifyProcurementGenerated(Long orderId, String orderNumber, Long fpoId, String fpoName, String season, Integer year, Integer total) {
        broadcastProcurementUpdate(ProcurementUpdateMessage.create(orderId, orderNumber, fpoId, fpoName, season, year, "DRAFT", total, "CREATED"));
    }
    public void notifyProcurementApproved(Long id, String orderNumber, Long fpoId, String type, String season, Integer year, Integer totalFarmers) {
        // Basic stub to satisfy the controller
        System.out.println("WebSocket Notification: Procurement " + orderNumber + " approved.");
    }
}