package com.fpo.repository;

import com.fpo.model.Farmer;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.math.BigDecimal;
import java.util.List;
import java.util.Optional;

/**
 * Repository interface for Farmer entity
 * Provides CRUD operations and custom queries for farmer management
 */
@Repository
public interface FarmerRepository extends JpaRepository<Farmer, Long> {

    // Basic finders
    Optional<Farmer> findByPhoneNumber(String phoneNumber);

    List<Farmer> findByFpoId(Long fpoId);

    List<Farmer> findByStatus(Farmer.FarmerStatus status);

    // Location-based queries
    List<Farmer> findByVillage(String village);

    List<Farmer> findByDistrict(String district);

    List<Farmer> findByState(String state);

    // Communication preference queries
    List<Farmer> findByPreferredLanguage(Farmer.Language language);

    List<Farmer> findByPreferredCommunicationChannel(Farmer.CommunicationChannel channel);

    List<Farmer> findByOptInNotifications(Boolean optIn);

    // Geospatial queries - Find farmers within radius
    @Query("SELECT f FROM Farmer f WHERE " +
            "6371 * acos(cos(radians(:latitude)) * cos(radians(f.latitude)) * " +
            "cos(radians(f.longitude) - radians(:longitude)) + " +
            "sin(radians(:latitude)) * sin(radians(f.latitude))) <= :radiusKm")
    List<Farmer> findFarmersWithinRadius(
            @Param("latitude") BigDecimal latitude,
            @Param("longitude") BigDecimal longitude,
            @Param("radiusKm") double radiusKm
    );

    // Response rate queries
    @Query("SELECT f FROM Farmer f WHERE f.responseRate >= :minRate ORDER BY f.responseRate DESC")
    List<Farmer> findFarmersWithHighResponseRate(@Param("minRate") BigDecimal minRate);

    @Query("SELECT f FROM Farmer f WHERE f.responseRate < :maxRate ORDER BY f.responseRate ASC")
    List<Farmer> findFarmersWithLowResponseRate(@Param("maxRate") BigDecimal maxRate);

    // FPO statistics
    @Query("SELECT COUNT(f) FROM Farmer f WHERE f.fpoId = :fpoId AND f.status = :status")
    long countByFpoIdAndStatus(@Param("fpoId") Long fpoId, @Param("status") Farmer.FarmerStatus status);

    @Query("SELECT SUM(f.totalLandAreaAcres) FROM Farmer f WHERE f.fpoId = :fpoId")
    BigDecimal getTotalLandAreaByFpo(@Param("fpoId") Long fpoId);
}