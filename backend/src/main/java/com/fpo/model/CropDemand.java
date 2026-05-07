package com.fpo.model;

import com.fasterxml.jackson.annotation.JsonIgnore;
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
@Table(name = "crop_demands", indexes = {
        @Index(name = "idx_farmer", columnList = "farmer_id"),
        @Index(name = "idx_season_year", columnList = "season,year"),
        @Index(name = "idx_status", columnList = "status")
})
@Data
@NoArgsConstructor
@AllArgsConstructor
public class CropDemand {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "farmer_id", nullable = false)
    @JsonIgnore
    private Farmer farmer;

    // --- MISSING LINK RESTORED HERE ---
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "procurement_order_id")
    @JsonIgnore
    private ProcurementOrder procurementOrder;
    // ----------------------------------

    @NotBlank(message = "Crop type is required")
    @Column(name = "crop_type", nullable = false, length = 100)
    private String cropType;

    @Column(name = "crop_variety", length = 100)
    private String cropVariety;

    @NotNull(message = "Planned area is required")
    @DecimalMin(value = "0.0", inclusive = false, message = "Area must be greater than 0")
    @Column(name = "planned_area_acres", nullable = false, precision = 10, scale = 2)
    private BigDecimal plannedAreaAcres;

    @NotNull(message = "Season is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "season", nullable = false, length = 20)
    private Season season;

    @NotNull(message = "Year is required")
    @Column(name = "year", nullable = false)
    private Integer year;

    // --- Input Requirements (Populated by ForecastingAgent) ---
    @Column(name = "seed_quantity_kg", precision = 10, scale = 2)
    private BigDecimal seedQuantityKg;

    @Column(name = "fertilizer_urea_kg", precision = 10, scale = 2)
    private BigDecimal fertilizerUreaKg;

    @Column(name = "fertilizer_dap_kg", precision = 10, scale = 2)
    private BigDecimal fertilizerDapKg;

    @Column(name = "fertilizer_potash_kg", precision = 10, scale = 2)
    private BigDecimal fertilizerPotashKg;

    @Column(name = "pesticide_requirement_liters", precision = 10, scale = 2)
    private BigDecimal pesticideRequirementLiters;

    @Column(name = "estimated_cost_inr", precision = 12, scale = 2)
    private BigDecimal estimatedCostInr;

    // --- Intelligence & Source Metadata ---
    @Column(name = "conversation_id", length = 100)
    private String conversationId;

    @Column(name = "confidence_score", precision = 5, scale = 2)
    private BigDecimal confidenceScore;

    @Column(name = "raw_response", columnDefinition = "TEXT")
    private String rawResponse;

    @Column(name = "extraction_explanation", columnDefinition = "TEXT")
    private String extractionExplanation;

    // --- Anomaly Tracking (Populated by AnomalyAgent) ---
    @Column(name = "has_anomaly")
    private Boolean hasAnomaly = false;

    @Column(name = "anomaly_type", length = 50)
    private String anomalyType;

    @Column(name = "anomaly_details", columnDefinition = "TEXT")
    private String anomalyDetails;

    // --- Status ---
    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 20)
    private DemandStatus status = DemandStatus.DRAFT;

    @Column(name = "admin_notes", columnDefinition = "TEXT")
    private String adminNotes;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;

    @Column(name = "survey_completed_at")
    private LocalDateTime surveyCompletedAt;

    @Column(name = "validated_at")
    private LocalDateTime validatedAt;

    // --- Enums ---
    public enum Season { KHARIF, RABI, ZAID, PERENNIAL }

    public enum DemandStatus {
        DRAFT,
        SUBMITTED,
        FLAGGED_FOR_REVIEW,
        VALIDATED,
        REJECTED,
        CONVERTED_TO_ORDER
    }
}