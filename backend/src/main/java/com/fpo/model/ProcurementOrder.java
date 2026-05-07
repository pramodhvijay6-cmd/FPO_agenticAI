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
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "procurement_orders")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ProcurementOrder {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @NotBlank(message = "Order number is required")
    @Column(name = "order_number", nullable = false, unique = true, length = 50)
    private String orderNumber;

    @NotNull(message = "FPO ID is required")
    @Column(name = "fpo_id", nullable = false)
    private Long fpoId;

    @NotNull(message = "Season is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "season", nullable = false, length = 20)
    private CropDemand.Season season;

    @NotNull(message = "Year is required")
    @Column(name = "year", nullable = false)
    private Integer year;

    // --- Aggregated Demand Metrics ---
    @Column(name = "total_farmers", nullable = false)
    private Integer totalFarmers = 0;

    @Column(name = "total_area_acres", precision = 12, scale = 2)
    private BigDecimal totalAreaAcres = BigDecimal.ZERO;

    // Totals for bulk ordering
    @Column(name = "total_seed_kg", precision = 12, scale = 2)
    private BigDecimal totalSeedKg = BigDecimal.ZERO;

    @Column(name = "total_fertilizer_urea_kg", precision = 12, scale = 2)
    private BigDecimal totalFertilizerUreaKg = BigDecimal.ZERO;

    // --- Intelligence & Strategy (Populated by Procurement Agent) ---

    // NEW: Detailed strategic plan (e.g., "Split order between Supplier A and B for risk mitigation")
    @Column(name = "ai_procurement_strategy", columnDefinition = "TEXT")
    private String aiProcurementStrategy;

    // NEW: Suggested talking points for the FPO manager to use with suppliers
    @Column(name = "negotiation_talking_points", columnDefinition = "TEXT")
    private String negotiationTalkingPoints;

    @Column(name = "supplier_quotes", columnDefinition = "JSON")
    private String supplierQuotes; // Stores the raw JSON quotes analyzed by Gemini

    // --- Financial Performance ---
    @Column(name = "estimated_total_cost_inr", precision = 15, scale = 2)
    private BigDecimal estimatedTotalCostInr = BigDecimal.ZERO;

    @Column(name = "actual_procurement_cost_inr", precision = 15, scale = 2)
    private BigDecimal actualProcurementCostInr;

    @Column(name = "savings_amount_inr", precision = 15, scale = 2)
    private BigDecimal savingsAmountInr;

    // --- Status & Lifecycle ---
    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 30)
    private OrderStatus status = OrderStatus.DRAFT;

    @Column(name = "approved_by")
    private String approvedBy;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;

    // --- Relationships ---
    @OneToMany(mappedBy = "procurementOrder")
    private List<CropDemand> includedDemands = new ArrayList<>();

    public enum OrderStatus {
        DRAFT, PENDING_APPROVAL, APPROVED, PURCHASE_ORDER_SENT, IN_TRANSIT, DELIVERED, COMPLETED
    }
}