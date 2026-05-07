package com.fpo.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "farmers", indexes = {
        @Index(name = "idx_phone", columnList = "phone_number"),
        @Index(name = "idx_fpo", columnList = "fpo_id"),
        @Index(name = "idx_location", columnList = "latitude,longitude")
})
@Data
@NoArgsConstructor
@AllArgsConstructor
public class Farmer {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @NotBlank(message = "Farmer name is required")
    @Column(name = "name", nullable = false, length = 100)
    private String name;

    @NotBlank(message = "Phone number is required")
    @Column(name = "phone_number", nullable = false, unique = true, length = 15)
    private String phoneNumber;

    @Email(message = "Invalid email format")
    @Column(name = "email", length = 100)
    private String email;

    @Column(name = "whatsapp_number", length = 15)
    private String whatsappNumber;

    @NotNull(message = "FPO ID is required")
    @Column(name = "fpo_id", nullable = false)
    private Long fpoId;

    @Column(name = "fpo_name", length = 200)
    private String fpoName;

    @NotNull(message = "Total land area is required")
    @Column(name = "total_land_area_acres", nullable = false, precision = 10, scale = 2)
    private BigDecimal totalLandAreaAcres;

    // --- Missing Fields Restored ---
    @Column(name = "irrigated_area_acres", precision = 10, scale = 2)
    private BigDecimal irrigatedAreaAcres;

    @Column(name = "latitude", precision = 10, scale = 6)
    private BigDecimal latitude;

    @Column(name = "longitude", precision = 10, scale = 6)
    private BigDecimal longitude;

    @Column(name = "district", length = 100)
    private String district;

    @Column(name = "pincode", length = 20)
    private String pincode;

    @Column(name = "registration_date")
    private LocalDateTime registrationDate;

    @Column(name = "last_contacted_at")
    private LocalDateTime lastContactedAt;
    // -------------------------------

    @Column(name = "soil_type", length = 50)
    private String soilType;

    @Column(name = "village", length = 100)
    private String village;

    @Column(name = "state", length = 100)
    private String state;

    @Enumerated(EnumType.STRING)
    @Column(name = "preferred_language", length = 20)
    private Language preferredLanguage = Language.HINDI;

    @Column(name = "current_conversation_state", length = 50)
    private String currentConversationState = "IDLE";

    @Column(name = "last_conversation_id", length = 100)
    private String lastConversationId;

    @Enumerated(EnumType.STRING)
    @Column(name = "preferred_communication_channel", length = 20)
    private CommunicationChannel preferredCommunicationChannel = CommunicationChannel.WHATSAPP;

    @Column(name = "opt_in_notifications")
    private Boolean optInNotifications = true;

    @Column(name = "total_interactions")
    private Integer totalInteractions = 0;

    @Column(name = "response_rate", precision = 5, scale = 2)
    private BigDecimal responseRate = BigDecimal.ZERO;

    @Column(name = "included_in_procurement")
    private Boolean includedInProcurement = false;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 20)
    private FarmerStatus status = FarmerStatus.ACTIVE;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;

    public enum Language { HINDI, ENGLISH, MARATHI, TAMIL, TELUGU, PUNJABI, KANNADA, GUJARATI, BENGALI, MALAYALAM, ODIA, ASSAMESE, BHOJPURI, MAITHILI, KONKANI }
    public enum CommunicationChannel { SMS, WHATSAPP, VOICE_CALL, EMAIL }
    public enum FarmerStatus { ACTIVE, INACTIVE, SUSPENDED, DELETED }

    public void incrementInteractions() {
        this.totalInteractions++;
        this.updatedAt = LocalDateTime.now();
    }

    public void updateResponseRate(boolean responded) {
        this.updatedAt = LocalDateTime.now();
    }
}