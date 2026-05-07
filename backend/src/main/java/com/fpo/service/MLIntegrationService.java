package com.fpo.service; // Assuming this is your package based on previous logs

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.math.BigDecimal;
import java.time.Duration;
import java.util.List;
import java.util.Map;

/**
 * Intelligent ML Integration Service
 * Acts as the bridge between the Java Backend and the Python Multi-Agent System.
 * Supports LLM-based intent parsing, demand calculation, and procurement optimization.
 */
@Service
@Slf4j
public class MLIntegrationService {

    private final WebClient webClient;

    public MLIntegrationService(@Value("${fpo.ml-service.base-url:http://localhost:8000}") String mlServiceUrl) {
        this.webClient = WebClient.builder()
                .baseUrl(mlServiceUrl)
                .defaultHeader(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
                // ADDED THIS LINE: Automatically authenticate every request to Python
                .defaultHeader("X-API-Key", "backend-key-67890")
                .build();
        log.info("ML Integration Service initialized targeting Agent Layer at: {}", mlServiceUrl);
    }

    /**
     * Parse farmer's natural language response using LLM Agents.
     * Supports 15 Indian languages and extracts Intent, Sentiment, and Reasoning.
     */
    public IntentParseResponse parseIntent(String farmerResponse, String language) {
        log.info("Requesting LLM Intent Parse for message: {}", farmerResponse);
        Map<String, Object> request = Map.of(
                "text", farmerResponse,
                "language", language != null ? language : "auto"
        );
        try {
            return webClient.post()
                    .uri("/api/ml/parse-intent")
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(IntentParseResponse.class)
                    .timeout(Duration.ofSeconds(20)) // Higher timeout for LLM reasoning
                    .block();
        } catch (Exception e) {
            log.error("Agent Parser Error: {}", e.getMessage());
            // Fallback for safety
            return new IntentParseResponse("Unknown", BigDecimal.ZERO, BigDecimal.ZERO,
                    "error", "NEUTRAL", "System timeout", "unknown");
        }
    }

    /**
     * Triggers the Python AI Outreach Agent to generate and send a localized survey.
     */
    public Map<String, Object> triggerAIBatchOutreach(String farmerName, String phone, String language, String season) {
        log.info("Commanding AI Outreach Agent to message {} in {}", farmerName, language);

        Map<String, Object> request = Map.of(
                "farmer_name", farmerName != null ? farmerName : "Farmer",
                "phone_number", phone,
                "language", language != null ? language : "Hindi",
                "fpo_name", "Local", // Replace with actual FPO name if available
                "season", season
        );

        try {
            return webClient.post()
                    .uri("/api/agents/outreach/send-survey") // The Python FastAPI route
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(Map.class)
                    .timeout(Duration.ofSeconds(15))
                    .block();
        } catch (Exception e) {
            log.error("Failed to trigger AI Outreach Agent: {}", e.getMessage());
            return Map.of("success", false, "error", e.getMessage());
        }
    }

    /**
     * Calculate precise input requirements (Seeds, Fertilizer, Pesticide).
     * Endpoint: POST /api/ml/calculate-demand
     */
    public DemandCalculationResponse calculateDemand(String cropType, BigDecimal areaAcres, String soilType) {
        log.info("Calculating input prescription for {} on {} acres", cropType, areaAcres);
        Map<String, Object> request = Map.of(
                "crop_type", cropType,
                "area_acres", areaAcres,
                "soil_type", soilType != null ? soilType : "Loamy Soil"
        );
        try {
            return webClient.post()
                    .uri("/api/ml/calculate-demand")
                    .bodyValue(request)
                    .retrieve()
                    .bodyToMono(DemandCalculationResponse.class)
                    .timeout(Duration.ofSeconds(10))
                    .block();
        } catch (Exception e) {
            log.error("Calculation Engine Error: {}", e.getMessage());
            throw new RuntimeException("Failed to calculate input demand", e);
        }
    }

    /**
     * Procurement Agent Optimization: Analyzes bulk demand against supplier quotes.
     */
    public Map<String, Object> getProcurementOptimization(List<Map<String, Object>> demands, List<Map<String, Object>> quotes) {
        log.info("Requesting Strategic Procurement Optimization for {} demand items", demands.size());
        Map<String, Object> request = Map.of(
                "demands", demands,
                "supplier_quotes", quotes
        );
        return webClient.post()
                .uri("/api/agents/procurement/optimize")
                .bodyValue(request)
                .retrieve()
                .bodyToMono(Map.class)
                .timeout(Duration.ofSeconds(30))
                .block();
    }

    /**
     * Analyze Sentiment of farmer response (Integrated into Intent Parser, but kept as standalone utility).
     */
    public SentimentAnalysisResponse analyzeSentiment(String text, String language) {
        Map<String, Object> request = Map.of("text", text, "language", language);
        return webClient.post()
                .uri("/api/ml/analyze-sentiment")
                .bodyValue(request)
                .retrieve()
                .bodyToMono(SentimentAnalysisResponse.class)
                .block();
    }

    public Map<String, Object> getDashboardSummary() {
        return webClient.get()
                .uri("/api/analytics/dashboard")
                .retrieve()
                .bodyToMono(Map.class)
                .timeout(Duration.ofSeconds(10))
                .block();
    }

    @SuppressWarnings("unchecked")
    public List<Map<String, Object>> getDemandTrends(String period) {
        return (List<Map<String, Object>>) (List<?>) webClient.get()
                .uri(uriBuilder -> uriBuilder.path("/api/analytics/trends/demand").queryParam("period", period).build())
                .retrieve()
                .bodyToFlux(Map.class)
                .collectList()
                .block();
    }

    public Map<String, Object> getEngagementMetrics() {
        return webClient.get()
                .uri("/api/analytics/engagement")
                .retrieve()
                .bodyToMono(Map.class)
                .block();
    }

    public record IntentParseResponse(
            String cropType,
            BigDecimal areaAcres,
            BigDecimal confidenceScore,
            String detectedIntent,
            String sentiment,
            String explanation,
            String languageUsed
    ) {}

    public record DemandCalculationResponse(
            BigDecimal seedQuantityKg,
            BigDecimal fertilizerUreaKg,
            BigDecimal fertilizerDapKg,
            BigDecimal fertilizerPotashKg,
            BigDecimal pesticideRequirementLiters,
            BigDecimal estimatedCostInr
    ) {}

    public record SentimentAnalysisResponse(
            String sentiment,
            BigDecimal confidenceScore
    ) {}
}