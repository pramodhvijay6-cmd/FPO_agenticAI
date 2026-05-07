package com.fpo.controller;

import com.fpo.model.CropDemand;
import com.fpo.repository.CropDemandRepository;
import com.fpo.service.MLIntegrationService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Slf4j
@RestController
@RequestMapping("/api/analytics")
@RequiredArgsConstructor
public class AnalyticsController {

    private final MLIntegrationService mlIntegrationService;
    private final CropDemandRepository demandRepository;

    @GetMapping("/dashboard")
    public ResponseEntity<Map<String, Object>> getDashboardSummary() {
        log.info("Fetching combined Dashboard Analytics...");
        
        // 1. Get Model/AI stats from Python
        Map<String, Object> aiStats = mlIntegrationService.getDashboardSummary();
        
        // 2. Get DB stats from Java
        long totalDemands = demandRepository.count();
        long validated = demandRepository.countByStatus(CropDemand.DemandStatus.VALIDATED);
        
        Map<String, Object> summary = new HashMap<>();
        if (aiStats != null) summary.putAll(aiStats);
        
        summary.put("totalDemands", totalDemands);
        summary.put("validatedDemands", validated);
        
        return ResponseEntity.ok(summary);
    }

    @GetMapping("/trends/demand")
    public ResponseEntity<List<Map<String, Object>>> getDemandTrends(@RequestParam(defaultValue = "30d") String period) {
        return ResponseEntity.ok(mlIntegrationService.getDemandTrends(period));
    }

    @GetMapping("/engagement")
    public ResponseEntity<Map<String, Object>> getEngagementMetrics() {
        return ResponseEntity.ok(mlIntegrationService.getEngagementMetrics());
    }

    @GetMapping("/cost-analysis")
    public ResponseEntity<Map<String, Object>> getCostAnalysis(@RequestParam String season, @RequestParam Integer year) {
        // Simple bridge to the existing logic or Python
        // Frontend expects: { total_farmers: X, aggregate_cost: Y }
        List<CropDemand> demands = demandRepository.findBySeasonAndYear(CropDemand.Season.valueOf(season.toUpperCase()), year);
        double totalCost = demands.stream().mapToDouble(d -> d.getEstimatedCostInr() != null ? d.getEstimatedCostInr().doubleValue() : 0).sum();
        
        return ResponseEntity.ok(Map.of(
            "total_farmers_analyzed", demands.size(),
            "aggregate_estimated_value_inr", totalCost,
            "avg_cost_per_farmer", demands.isEmpty() ? 0 : totalCost / demands.size()
        ));
    }
}
