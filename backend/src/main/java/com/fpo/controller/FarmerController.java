package com.fpo.controller;

import com.fpo.model.Farmer;
import com.fpo.service.FarmerService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.math.BigDecimal;
import java.util.List;
import java.util.Map;

/**
 * Intelligent Farmer Management Controller
 * Provides endpoints for farmer lifecycle, geospatial search, and AI conversation state tracking.
 */
@RestController
@RequestMapping("/api/farmers")
@RequiredArgsConstructor
@Slf4j
@Tag(name = "Farmer Management", description = "APIs for managing member farmers and AI interaction states")
public class FarmerController {

    private final FarmerService farmerService;

    /**
     * Register a new farmer and initialize AI context
     */
    @PostMapping
    @Operation(summary = "Register farmer", description = "Create a new farmer profile with initial AI state set to IDLE")
    public ResponseEntity<Farmer> registerFarmer(@Valid @RequestBody Farmer farmer) {
        log.info("POST /api/farmers - Registering: {}", farmer.getName());
        Farmer registered = farmerService.registerFarmer(farmer);
        return ResponseEntity.status(HttpStatus.CREATED).body(registered);
    }

    /**
     * Get all farmers
     */
    @GetMapping
    @Operation(summary = "Get all farmers", description = "Retrieve list of all registered farmers")
    public ResponseEntity<List<Farmer>> getAllFarmers() {
        log.info("GET /api/farmers - Fetching all");
        return ResponseEntity.ok(farmerService.getAllFarmers());
    }

    /**
     * Get farmer by ID
     */
    @GetMapping("/{id}")
    @Operation(summary = "Get farmer by ID", description = "Retrieve specific farmer details")
    public ResponseEntity<Farmer> getFarmerById(@PathVariable Long id) {
        log.info("GET /api/farmers/{} - Fetching farmer", id);
        return ResponseEntity.ok(farmerService.getFarmerById(id));
    }

    /**
     * Update farmer details including AI context fields
     */
    @PutMapping("/{id}")
    @Operation(summary = "Update farmer", description = "Update existing farmer details and agent conversation state")
    public ResponseEntity<Farmer> updateFarmer(@PathVariable Long id, @Valid @RequestBody Farmer farmer) {
        log.info("PUT /api/farmers/{} - Updating profile", id);
        return ResponseEntity.ok(farmerService.updateFarmer(id, farmer));
    }

    /**
     * NEW: Update AI Conversation State
     * Used by AgentCoordinator to track if a farmer is currently in a survey or advisory session.
     */
    @PatchMapping("/{id}/conversation-state")
    @Operation(summary = "Update AI state", description = "Manually transition the farmer's AI conversation state")
    public ResponseEntity<Void> updateState(@PathVariable Long id, @RequestBody Map<String, String> stateData) {
        String newState = stateData.get("state");
        String conversationId = stateData.get("conversationId");
        log.info("PATCH /api/farmers/{}/conversation-state - New State: {}", id, newState);
        farmerService.updateConversationState(id, newState, conversationId);
        return ResponseEntity.noContent().build();
    }

    /**
     * Geospatial Search: Farmers within a specific radius
     */
    @GetMapping("/nearby")
    @Operation(summary = "Find nearby farmers", description = "Find farmers within a specific radius for logistics optimization")
    public ResponseEntity<List<Farmer>> getFarmersNearby(
            @RequestParam BigDecimal latitude,
            @RequestParam BigDecimal longitude,
            @RequestParam(defaultValue = "10.0") double radiusKm) {
        log.info("GET /api/farmers/nearby - lat={}, lng={}, radius={}km", latitude, longitude, radiusKm);
        return ResponseEntity.ok(farmerService.getFarmersWithinRadius(latitude, longitude, radiusKm));
    }

    /**
     * Filter farmers by language (Supporting 15 Regional Languages)
     */
    @GetMapping("/language/{language}")
    @Operation(summary = "Filter by language", description = "Get farmers by preferred regional language")
    public ResponseEntity<List<Farmer>> getFarmersByLanguage(@PathVariable Farmer.Language language) {
        log.info("GET /api/farmers/language/{} - Filtering", language);
        return ResponseEntity.ok(farmerService.getFarmersByLanguage(language));
    }

    /**
     * Record interaction and update response rate analytics
     */
    @PostMapping("/{id}/interactions")
    @Operation(summary = "Record interaction", description = "Logs response and updates farmer engagement metrics")
    public ResponseEntity<Void> recordInteraction(@PathVariable Long id, @RequestBody Map<String, Boolean> request) {
        boolean responded = request.getOrDefault("responded", false);
        log.info("POST /api/farmers/{}/interactions - Farmer responded: {}", id, responded);
        farmerService.recordInteraction(id, responded);
        return ResponseEntity.ok().build();
    }

    /**
     * Update regional communication preferences
     */
    @PatchMapping("/{id}/preferences")
    @Operation(summary = "Update preferences", description = "Update language and notification settings")
    public ResponseEntity<Farmer> updatePreferences(@PathVariable Long id, @RequestBody PreferencesUpdateRequest request) {
        log.info("PATCH /api/farmers/{}/preferences - Updating for {}", id, request.language());
        Farmer updated = farmerService.updateCommunicationPreferences(
                id, request.language(), request.channel(), request.optInNotifications()
        );
        return ResponseEntity.ok(updated);
    }

    /**
     * Get FPO Dashboard Statistics
     */
    @GetMapping("/fpo/{fpoId}/statistics")
    @Operation(summary = "FPO Stats", description = "Aggregated analytics for an FPO dashboard")
    public ResponseEntity<FarmerService.FpoStatistics> getFpoStatistics(@PathVariable Long fpoId) {
        log.info("GET /api/farmers/fpo/{}/statistics", fpoId);
        return ResponseEntity.ok(farmerService.getFpoStatistics(fpoId));
    }

    /**
     * Get farmers by FPO
     */
    @GetMapping("/fpo/{fpoId}")
    public ResponseEntity<List<Farmer>> getFarmersByFpo(@PathVariable Long fpoId) {
        return ResponseEntity.ok(farmerService.getFarmersByFpo(fpoId));
    }

    /**
     * Deactivate Farmer Profile
     */
    @PostMapping("/{id}/deactivate")
    public ResponseEntity<Void> deactivate(@PathVariable Long id) {
        farmerService.deactivateFarmer(id);
        return ResponseEntity.ok().build();
    }

    /**
     * Delete Farmer (Soft Delete)
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        farmerService.deleteFarmer(id);
        return ResponseEntity.noContent().build();
    }

    // DTO for Preference Updates
    public record PreferencesUpdateRequest(
            Farmer.Language language,
            Farmer.CommunicationChannel channel,
            Boolean optInNotifications
    ) {}
}