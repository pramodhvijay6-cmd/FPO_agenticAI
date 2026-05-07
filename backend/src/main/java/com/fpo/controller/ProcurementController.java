package com.fpo.controller;

import com.fpo.model.ProcurementOrder;
import com.fpo.model.CropDemand;
import com.fpo.repository.ProcurementOrderRepository;
import com.fpo.repository.CropDemandRepository;
import com.fpo.service.MLIntegrationService;
import com.fpo.service.WebSocketService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Intelligent Procurement Controller
 * Manages bulk ordering, supplier quote analysis, and AI-optimized purchasing strategies.
 */
@RestController
@RequestMapping("/api/procurement")
@RequiredArgsConstructor
@Slf4j
@Tag(name = "Procurement Management", description = "APIs for bulk procurement and AI cost optimization")
public class ProcurementController {

    private final ProcurementOrderRepository procurementOrderRepository;
    private final CropDemandRepository demandRepository;
    private final MLIntegrationService mlIntegrationService;
    private final WebSocketService webSocketService;

    /**
     * Generate an optimized bulk order using the Procurement Agent (LLM).
     */
    @PostMapping("/generate")
    @Operation(summary = "Generate AI-Optimized Order", description = "Consolidates demands and uses LLM to select best suppliers")
    public ResponseEntity<ProcurementOrder> generateOrder(@RequestBody ProcurementGenerationRequest request) {
        log.info("Generating optimized procurement for {} season {}", request.season(), request.year());

        // 1. Fetch Validated Demands for the season
        List<CropDemand> demands = demandRepository.findPendingForProcurement(
                request.season(), request.year(), CropDemand.DemandStatus.VALIDATED);

        if (demands.isEmpty()) {
            return ResponseEntity.noContent().build();
        }

        // 2. Call Python Procurement Agent for Strategy
        Map<String, Object> optimization = mlIntegrationService.getProcurementOptimization((List) demands, request.supplierQuotes());

        // 3. Map the result to a new ProcurementOrder
        ProcurementOrder order = new ProcurementOrder();
        order.setOrderNumber("PO-" + UUID.randomUUID().toString().substring(0, 8).toUpperCase());
        order.setFpoId(request.fpoId());
        order.setSeason(request.season());
        order.setYear(request.year());
        order.setTotalFarmers(demands.size());

        // Populate Strategic Fields from AI result
        order.setAiProcurementStrategy((String) optimization.get("strategy_explanation"));
        order.setNegotiationTalkingPoints((String) optimization.get("negotiation_points"));

        // Update included demands
        demands.forEach(d -> d.setStatus(CropDemand.DemandStatus.CONVERTED_TO_ORDER));
        order.setIncludedDemands(demands);

        ProcurementOrder saved = procurementOrderRepository.save(order);

        // 4. Notify Dashboard
        webSocketService.notifyProcurementGenerated(
                saved.getId(), saved.getOrderNumber(), saved.getFpoId(),
                "FPO Member Order", saved.getSeason().name(), saved.getYear(), saved.getTotalFarmers()
        );

        return ResponseEntity.status(HttpStatus.CREATED).body(saved);
    }

    @GetMapping("/orders")
    public ResponseEntity<List<ProcurementOrder>> getAllOrders() {
        return ResponseEntity.ok(procurementOrderRepository.findAll());
    }

    /**
     * Approve a procurement order (Admin Action)
     */
    @PutMapping("/orders/{id}/approve")
    @Operation(summary = "Approve Order", description = "Finalizes the procurement order after admin review")
    public ResponseEntity<ProcurementOrder> approveOrder(@PathVariable Long id, @RequestParam(required = false) String approverName) {
        log.info("Approving Procurement Order ID: {} by {}", id, approverName);

        ProcurementOrder order = procurementOrderRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Order not found"));

        order.setStatus(ProcurementOrder.OrderStatus.APPROVED);
        order.setApprovedBy(approverName != null ? approverName : "Admin");

        ProcurementOrder updated = procurementOrderRepository.save(order);

        webSocketService.notifyProcurementApproved(
                updated.getId(), updated.getOrderNumber(), updated.getFpoId(),
                "FPO Member Order", updated.getSeason().name(), updated.getYear(), updated.getTotalFarmers()
        );

        return ResponseEntity.ok(updated);
    }

    @PatchMapping("/orders/{id}/status")
    public ResponseEntity<ProcurementOrder> updateOrderStatus(@PathVariable Long id, @RequestBody Map<String, String> body) {
        ProcurementOrder order = procurementOrderRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Order not found"));
        order.setStatus(ProcurementOrder.OrderStatus.valueOf(body.get("status")));
        return ResponseEntity.ok(procurementOrderRepository.save(order));
    }

    @GetMapping("/orders/{id}")
    public ResponseEntity<ProcurementOrder> getOrderById(@PathVariable Long id) {
        return procurementOrderRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/fpo/{fpoId}")
    public ResponseEntity<List<ProcurementOrder>> getOrdersByFpo(@PathVariable Long fpoId) {
        return ResponseEntity.ok(procurementOrderRepository.findByFpoId(fpoId));
    }

    // DTOs for Request Mapping
    public record ProcurementGenerationRequest(
            Long fpoId,
            CropDemand.Season season,
            Integer year,
            List<Map<String, Object>> supplierQuotes
    ) {}
}