package com.fpo.service;

import com.fpo.model.Farmer;
import com.fpo.repository.FarmerRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Intelligent Farmer Service
 * Handles business logic for farmer registration and manages AI conversation states
 * for 15 Indian regional languages.
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional
public class FarmerService {

    private final FarmerRepository farmerRepository;

    /**
     * Register a new farmer and initialize AI context
     */
    public Farmer registerFarmer(Farmer farmer) {
        log.info("Registering new farmer: {}", farmer.getName());

        // Check for duplicate phone number
        Optional<Farmer> existing = farmerRepository.findByPhoneNumber(farmer.getPhoneNumber());
        if (existing.isPresent()) {
            throw new IllegalArgumentException("Farmer with phone number " + farmer.getPhoneNumber() + " already exists");
        }

        // Initialize Metadata
        farmer.setRegistrationDate(LocalDateTime.now());
        farmer.setStatus(Farmer.FarmerStatus.ACTIVE);
        farmer.setCurrentConversationState("IDLE"); // Initial state for AI Agent

        // Default WhatsApp to phone if not provided
        if (farmer.getWhatsappNumber() == null || farmer.getWhatsappNumber().isEmpty()) {
            farmer.setWhatsappNumber(farmer.getPhoneNumber());
        }

        Farmer saved = farmerRepository.save(farmer);
        log.info("Farmer registered successfully with ID: {} and default state: IDLE", saved.getId());
        return saved;
    }

    /**
     * Update farmer details including Intelligent Agent metadata
     */
    public Farmer updateFarmer(Long farmerId, Farmer updatedFarmer) {
        log.info("Updating farmer and AI context for ID: {}", farmerId);
        Farmer existing = farmerRepository.findById(farmerId)
                .orElseThrow(() -> new IllegalArgumentException("Farmer not found with ID: " + farmerId));

        // Update Core Fields
        existing.setName(updatedFarmer.getName());
        existing.setEmail(updatedFarmer.getEmail());
        existing.setWhatsappNumber(updatedFarmer.getWhatsappNumber());
        existing.setTotalLandAreaAcres(updatedFarmer.getTotalLandAreaAcres());

        // Ensure these fields exist in your updated Farmer.java
        existing.setIrrigatedAreaAcres(updatedFarmer.getIrrigatedAreaAcres());
        existing.setSoilType(updatedFarmer.getSoilType());
        existing.setLatitude(updatedFarmer.getLatitude());
        existing.setLongitude(updatedFarmer.getLongitude());
        existing.setVillage(updatedFarmer.getVillage());
        existing.setDistrict(updatedFarmer.getDistrict());
        existing.setState(updatedFarmer.getState());
        existing.setPincode(updatedFarmer.getPincode());

        // Update Language (Supporting 15 Regional Languages)
        existing.setPreferredLanguage(updatedFarmer.getPreferredLanguage());
        existing.setPreferredCommunicationChannel(updatedFarmer.getPreferredCommunicationChannel());

        // Update Intelligent Agent Context
        existing.setCurrentConversationState(updatedFarmer.getCurrentConversationState());
        existing.setLastConversationId(updatedFarmer.getLastConversationId());

        return farmerRepository.save(existing);
    }

    /**
     * Transition the farmer's conversation state (e.g., IDLE -> SURVEY_SENT)
     * This allows the Agent Coordinator to know what the farmer is replying to.
     */
    public void updateConversationState(Long farmerId, String state, String conversationId) {
        Farmer farmer = getFarmerById(farmerId);
        farmer.setCurrentConversationState(state);
        if (conversationId != null) {
            farmer.setLastConversationId(conversationId);
        }
        farmerRepository.save(farmer);
        log.info("Farmer {} state transitioned to: {}", farmerId, state);
    }

    /**
     * Record interaction and automatically handle state resets
     */
    public void recordInteraction(Long farmerId, boolean responded) {
        Farmer farmer = getFarmerById(farmerId);
        farmer.updateResponseRate(responded);

        // Logic: If the farmer responds during a survey, move state to PROCESSING
        if (responded && "SURVEY_SENT".equals(farmer.getCurrentConversationState())) {
            farmer.setCurrentConversationState("PROCESSING_DEMAND");
        }

        farmer.setLastContactedAt(LocalDateTime.now());
        farmerRepository.save(farmer);
        log.info("Recorded interaction for farmer {}. Responded: {}", farmerId, responded);
    }

    /**
     * Retrieve full context for AI Agent reasoning
     */
    @Transactional(readOnly = true)
    public Farmer getFarmerById(Long farmerId) {
        return farmerRepository.findById(farmerId)
                .orElseThrow(() -> new IllegalArgumentException("Farmer not found with ID: " + farmerId));
    }

    @Transactional(readOnly = true)
    public Optional<Farmer> getFarmerByPhoneNumber(String phoneNumber) {
        return farmerRepository.findByPhoneNumber(phoneNumber);
    }

    @Transactional(readOnly = true)
    public List<Farmer> getFarmersByFpo(Long fpoId) {
        return farmerRepository.findByFpoId(fpoId);
    }

    // --- NEW METHODS ADDED FOR FARMER CONTROLLER ---

    @Transactional(readOnly = true)
    public List<Farmer> getAllFarmers() {
        return farmerRepository.findAll();
    }

    @Transactional(readOnly = true)
    public List<Farmer> getFarmersByLanguage(Farmer.Language language) {
        return farmerRepository.findAll().stream()
                .filter(f -> f.getPreferredLanguage() == language)
                .toList();
    }

    public Farmer updateCommunicationPreferences(Long id, Farmer.Language lang, Farmer.CommunicationChannel channel, Boolean optIn) {
        Farmer farmer = getFarmerById(id);
        if (lang != null) {
            farmer.setPreferredLanguage(lang);
        }
        if (channel != null) {
            farmer.setPreferredCommunicationChannel(channel);
        }
        return farmerRepository.save(farmer);
    }
    // -----------------------------------------------

    /**
     * Status Management Logic
     */
    public void deactivateFarmer(Long farmerId) {
        Farmer farmer = getFarmerById(farmerId);
        farmer.setStatus(Farmer.FarmerStatus.INACTIVE);
        farmer.setCurrentConversationState("DISABLED");
        farmerRepository.save(farmer);
    }

    public void deleteFarmer(Long farmerId) {
        Farmer farmer = getFarmerById(farmerId);
        farmer.setStatus(Farmer.FarmerStatus.DELETED);
        farmerRepository.save(farmer);
    }

    /**
     * Geospatial Analytics
     */
    @Transactional(readOnly = true)
    public List<Farmer> getFarmersWithinRadius(BigDecimal latitude, BigDecimal longitude, double radiusKm) {
        return farmerRepository.findFarmersWithinRadius(latitude, longitude, radiusKm);
    }

    /**
     * Statistics for FPO Dashboard
     */
    @Transactional(readOnly = true)
    public FpoStatistics getFpoStatistics(Long fpoId) {
        long activeFarmers = farmerRepository.countByFpoIdAndStatus(fpoId, Farmer.FarmerStatus.ACTIVE);
        List<Farmer> fpoFarmers = farmerRepository.findByFpoId(fpoId);

        BigDecimal totalLandArea = fpoFarmers.stream()
                .map(Farmer::getTotalLandAreaAcres)
                .reduce(BigDecimal.ZERO, BigDecimal::add);

        return new FpoStatistics(
                fpoId,
                fpoFarmers.size(),
                activeFarmers,
                totalLandArea
        );
    }

    public record FpoStatistics(
            Long fpoId,
            long totalFarmers,
            long activeFarmers,
            BigDecimal totalLandAreaAcres
    ) {}
}