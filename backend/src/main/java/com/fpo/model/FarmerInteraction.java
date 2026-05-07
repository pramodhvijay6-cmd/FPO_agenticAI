package com.fpo.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;

import java.math.BigDecimal;
import java.time.LocalDateTime;

/**
 * FarmerInteraction Entity - Agent Conversation Logs
 * Tracks all SMS/WhatsApp/Voice interactions between agents and farmers
 * Used for analytics, response rate tracking, and audit trails
 */
@Entity
@Table(name = "farmer_interactions", indexes = {
        @Index(name = "idx_farmer", columnList = "farmer_id"),
        @Index(name = "idx_conversation", columnList = "conversation_id"),
        @Index(name = "idx_channel", columnList = "channel"),
        @Index(name = "idx_created", columnList = "created_at")
})
@Data
@NoArgsConstructor
@AllArgsConstructor
public class FarmerInteraction {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "farmer_id", nullable = false)
    private Farmer farmer;

    @NotBlank(message = "Conversation ID is required")
    @Column(name = "conversation_id", nullable = false, length = 100)
    private String conversationId;

    @NotNull(message = "Interaction type is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "interaction_type", nullable = false, length = 30)
    private InteractionType interactionType;

    @NotNull(message = "Communication channel is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "channel", nullable = false, length = 20)
    private CommunicationChannel channel;

    @NotNull(message = "Direction is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "direction", nullable = false, length = 10)
    private Direction direction;

    // --- Message Content ---
    @Column(name = "message_content", columnDefinition = "TEXT")
    private String messageContent;

    @Column(name = "agent_message", columnDefinition = "TEXT")
    private String agentMessage;

    @Column(name = "farmer_response", columnDefinition = "TEXT")
    private String farmerResponse;

    // NEW: Stores the LLM's explanation of its own reasoning
    @Column(name = "agent_explanation", columnDefinition = "TEXT")
    private String agentExplanation;

    // --- Agent Details ---
    @Column(name = "agent_id", length = 100)
    private String agentId;

    @Column(name = "agent_type", length = 50)
    private String agentType; // outreach_agent, forecasting_agent, etc.

    // --- Intelligence Analysis (populated by Gemini) ---
    @Column(name = "detected_intent", length = 100)
    private String detectedIntent;

    @Column(name = "intent_confidence", precision = 5, scale = 2)
    private BigDecimal intentConfidence;

    @Enumerated(EnumType.STRING)
    @Column(name = "sentiment", length = 20)
    private Sentiment sentiment;

    @Column(name = "language_used", length = 20)
    private String languageUsed; // Supports all 15 languages

    // --- Status and Tracking ---
    @Column(name = "farmer_responded")
    private Boolean farmerResponded = false;

    @Enumerated(EnumType.STRING)
    @Column(name = "interaction_status", nullable = false, length = 20)
    private InteractionStatus interactionStatus = InteractionStatus.INITIATED;

    @Column(name = "message_id", length = 100)
    private String messageId;

    @Column(name = "metadata", columnDefinition = "JSON")
    private String metadata; // Stores raw JSON attributes from Python agents

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    // --- Enums ---
    public enum InteractionType {
        SURVEY_OUTREACH, FOLLOW_UP, CLARIFICATION, CONFIRMATION,
        REMINDER, PROCUREMENT_UPDATE, GENERAL_INQUIRY, ADVISORY, ANOMALY_ALERT
    }

    public enum Direction { OUTBOUND, INBOUND }

    public enum CommunicationChannel { SMS, WHATSAPP, VOICE }

    public enum Sentiment { POSITIVE, NEUTRAL, NEGATIVE, CONFUSED, FRUSTRATED }

    public enum InteractionStatus { INITIATED, SENT, DELIVERED, READ, RESPONDED, FAILED, TIMEOUT, COMPLETED }

    // --- Helper Methods ---
    public void markAsResponded(String response) {
        this.farmerResponded = true;
        this.farmerResponse = response;
        this.interactionStatus = InteractionStatus.RESPONDED;
    }
}