package com.fpo.controller;

import com.fpo.model.CropDemand;
import com.fpo.model.Farmer;
import com.fpo.repository.CropDemandRepository;
import com.fpo.repository.FarmerRepository;
import com.fpo.service.MLIntegrationService;
import com.fpo.service.WebSocketService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import org.springframework.transaction.annotation.Transactional;

/**
 * Intelligent Demand Management Controller
 * Receives natural language demand extracted by Python Multi-Agent System.
 */
@RestController
@RequestMapping("/demands") // FIX: Removed /api to prevent /api/api double mapping
@RequiredArgsConstructor
@Slf4j
@Tag(name = "Demand Management", description = "AI-powered crop demand forecasting and validation")
public class DemandController {

    private final CropDemandRepository demandRepository;
    private final FarmerRepository farmerRepository;
    private final MLIntegrationService mlIntegrationService;
    private final WebSocketService webSocketService;

    /**
     * AI-Driven Demand Creation: Receives payload directly from Python AgentCoordinator.
     */
    @PostMapping("/from-survey")
    @Operation(summary = "Process Survey Response", description = "Saves demand extracted by Python MAS")
    public ResponseEntity<Void> createDemandFromSurvey(@RequestBody AgentDemandPayload request) {

        log.info("Receiving AI-parsed demand for Farmer ID {}: {} acres of {}",
                request.farmerId(), request.plannedAreaAcres(), request.cropType());

        Farmer farmer = farmerRepository.findById(request.farmerId())
                .orElseThrow(() -> new IllegalArgumentException("Farmer not found"));

        // 1. Offload to a completely separate background thread
        java.util.concurrent.CompletableFuture.runAsync(() -> {
            try {
                // Wait 1 second to guarantee Python has unblocked its server
                Thread.sleep(1000);

                log.info("Background thread starting math calculation...");
                MLIntegrationService.DemandCalculationResponse calculation = mlIntegrationService.calculateDemand(
                        request.cropType(),
                        request.plannedAreaAcres(),
                        farmer.getSoilType() != null ? farmer.getSoilType() : "General"
                );

                // Build Intelligent Demand Entity
                CropDemand demand = new CropDemand();
                demand.setFarmer(farmer);
                demand.setCropType(request.cropType());
                demand.setPlannedAreaAcres(request.plannedAreaAcres());

                try {
                    demand.setSeason(CropDemand.Season.valueOf(request.season() != null ? request.season().toUpperCase() : "KHARIF"));
                } catch (Exception e) {
                    demand.setSeason(CropDemand.Season.KHARIF);
                }

                demand.setYear(request.year());

                // Fill Input Requirements
                demand.setSeedQuantityKg(calculation.seedQuantityKg());
                demand.setFertilizerUreaKg(calculation.fertilizerUreaKg());
                demand.setFertilizerDapKg(calculation.fertilizerDapKg());
                demand.setFertilizerPotashKg(calculation.fertilizerPotashKg());
                demand.setPesticideRequirementLiters(calculation.pesticideRequirementLiters());
                demand.setEstimatedCostInr(calculation.estimatedCostInr());

                // Metadata
                demand.setConfidenceScore(request.confidenceScore());
                demand.setExtractionExplanation(request.explanation());
                demand.setRawResponse(request.farmerResponse());
                demand.setConversationId(request.conversationId());
                demand.setSurveyCompletedAt(LocalDateTime.now());
                demand.setStatus(CropDemand.DemandStatus.SUBMITTED);

                demandRepository.save(demand);
                log.info("✅ SUCCESS: Async Demand completely saved to database for Farmer {}", farmer.getName());

            } catch (Exception e) {
                log.error("Async Calculation Failed: {}", e.getMessage());
            }
        });

        // 2. IMMEDIATELY tell Python "I got it!" so Python can unfreeze
        return ResponseEntity.status(HttpStatus.ACCEPTED).build();
    }

    @GetMapping
    public ResponseEntity<List<CropDemand>> getAll() {
        return ResponseEntity.ok(demandRepository.findAll());
    }

    @GetMapping("/{id}")
    public ResponseEntity<CropDemand> getById(@PathVariable Long id) {
        return demandRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/season/{season}/year/{year}")
    public ResponseEntity<List<CropDemand>> getBySeason(@PathVariable String season, @PathVariable Integer year) {
        try {
            CropDemand.Season s = CropDemand.Season.valueOf(season.toUpperCase());
            return ResponseEntity.ok(demandRepository.findBySeasonAndYear(s, year));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().build();
        }
    }

    @GetMapping("/crop/{crop}")
    public ResponseEntity<List<CropDemand>> getByCrop(@PathVariable String crop) {
        return ResponseEntity.ok(demandRepository.findByCropType(crop));
    }

    @GetMapping("/farmer/{farmerId}")
    public ResponseEntity<List<CropDemand>> getByFarmer(@PathVariable Long farmerId) {
        return ResponseEntity.ok(demandRepository.findByFarmerIdOrderByCreatedAtDesc(farmerId));
    }

    @PostMapping("/{id}/validate")
    @Transactional
    public ResponseEntity<CropDemand> validate(@PathVariable Long id, @RequestBody Map<String, String> body) {
        CropDemand demand = demandRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Demand not found"));
        demand.setStatus(CropDemand.DemandStatus.VALIDATED);
        demand.setAdminNotes(body.get("adminNotes"));
        demand.setValidatedAt(LocalDateTime.now());
        return ResponseEntity.ok(demandRepository.save(demand));
    }

    @PostMapping("/{id}/reject")
    @Transactional
    public ResponseEntity<CropDemand> reject(@PathVariable Long id, @RequestBody Map<String, String> body) {
        CropDemand demand = demandRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Demand not found"));
        demand.setStatus(CropDemand.DemandStatus.REJECTED);
        demand.setAdminNotes(body.get("adminNotes"));
        return ResponseEntity.ok(demandRepository.save(demand));
    }

    @GetMapping("/aggregation/crop-wise")
    public ResponseEntity<List<Map<String, Object>>> getCropWiseAggregation(
            @RequestParam String season, @RequestParam Integer year) {
        try {
            CropDemand.Season s = CropDemand.Season.valueOf(season.toUpperCase());
            List<Object[]> stats = demandRepository.getCropWiseStatistics(s, year, CropDemand.DemandStatus.SUBMITTED);
            // Also include VALIDATED and SUBMITTED? Frontend usually wants "Total" validated vs submitted.
            // For now, let's include all non-rejected for aggregation or just follow the frontend's simple call.
            List<Map<String, Object>> result = stats.stream().map(row -> Map.of(
                    "cropType", row[0],
                    "count", row[1],
                    "totalArea", row[2]
            )).toList();
            return ResponseEntity.ok(result);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().build();
        }
    }

    /**
     * Retrieve all demands flagged by the Anomaly Agent for review.
     */
    @GetMapping("/review/anomalies")
    public ResponseEntity<List<CropDemand>> getAnomaliesForReview() {
        return ResponseEntity.ok(demandRepository.findByStatus(CropDemand.DemandStatus.FLAGGED_FOR_REVIEW));
    }

    // --- DTO matched EXACTLY to Python payload ---
    public record AgentDemandPayload(
            Long farmerId,
            String farmerResponse,
            String cropType,
            BigDecimal plannedAreaAcres,
            BigDecimal confidenceScore,
            String explanation,
            String season,
            Integer year,
            String conversationId
    ) {}
}
