package com.fpo.model;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.CreationTimestamp;
import org.hibernate.annotations.UpdateTimestamp;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDateTime;

@Entity
@Table(name = "procurement_items", indexes = {
        @Index(name = "idx_order", columnList = "procurement_order_id"),
        @Index(name = "idx_item_type", columnList = "item_type,crop_type")
})
@Data
@NoArgsConstructor
@AllArgsConstructor
public class ProcurementItem {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "procurement_order_id", nullable = false)
    private ProcurementOrder procurementOrder;

    @NotNull(message = "Item type is required")
    @Enumerated(EnumType.STRING)
    @Column(name = "item_type", nullable = false, length = 30)
    private ItemType itemType;

    @NotBlank(message = "Item name is required")
    @Column(name = "item_name", nullable = false, length = 200)
    private String itemName;

    // --- NEW: Agent Insights ---
    // Stores why the Procurement Agent picked this specific brand/item
    @Column(name = "agent_selection_reason", columnDefinition = "TEXT")
    private String agentSelectionReason;

    // Stores the regional/local name used in the conversation (e.g., "Sona" for Urea)
    @Column(name = "local_item_alias", length = 100)
    private String localItemAlias;

    @Column(name = "crop_type", length = 100)
    private String cropType;

    @Column(name = "brand", length = 100)
    private String brand;

    // --- Quantity & Cost ---
    @NotNull(message = "Quantity is required")
    @Column(name = "quantity", nullable = false, precision = 12, scale = 2)
    private BigDecimal quantity;

    @NotBlank(message = "Unit is required")
    @Column(name = "unit", nullable = false, length = 20)
    private String unit;

    @NotNull(message = "Unit price is required")
    @Column(name = "unit_price_inr", nullable = false, precision = 10, scale = 2)
    private BigDecimal unitPriceInr;

    @Column(name = "total_price_inr", precision = 15, scale = 2)
    private BigDecimal totalPriceInr;

    @Column(name = "discount_percentage", precision = 5, scale = 2)
    private BigDecimal discountPercentage;

    // --- Status ---
    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, length = 30)
    private ItemStatus status = ItemStatus.PENDING;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;

    // --- Enums ---
    public enum ItemType {
        SEED, FERTILIZER_UREA, FERTILIZER_DAP, FERTILIZER_POTASH,
        PESTICIDE, MICRONUTRIENT, ORGANIC_MANURE, OTHER
    }

    public enum ItemStatus {
        PENDING, ORDERED, IN_TRANSIT, RECEIVED, QUALITY_CHECKED, DISTRIBUTED
    }

    // --- Logic ---
    @PrePersist
    @PreUpdate
    public void calculatePrices() {
        if (quantity != null && unitPriceInr != null) {
            BigDecimal base = quantity.multiply(unitPriceInr);
            if (discountPercentage != null && discountPercentage.compareTo(BigDecimal.ZERO) > 0) {
                BigDecimal discount = base.multiply(discountPercentage).divide(BigDecimal.valueOf(100), 2, RoundingMode.HALF_UP);
                this.totalPriceInr = base.subtract(discount);
            } else {
                this.totalPriceInr = base;
            }
        }
    }
}