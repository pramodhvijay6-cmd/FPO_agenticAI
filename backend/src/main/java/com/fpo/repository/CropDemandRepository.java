package com.fpo.repository;

import com.fpo.model.CropDemand;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

public interface CropDemandRepository extends JpaRepository<CropDemand, Long> {

    // ================= BASIC =================
    List<CropDemand> findByFarmerId(Long farmerId);

    List<CropDemand> findByFarmerIdOrderByCreatedAtDesc(Long farmerId);

    Optional<CropDemand> findByFarmerIdAndSeasonAndYear(
            Long farmerId,
            CropDemand.Season season,
            Integer year
    );

    boolean existsByFarmerIdAndSeasonAndYear(
            Long farmerId,
            CropDemand.Season season,
            Integer year
    );

    // ================= SEASON =================
    List<CropDemand> findBySeason(CropDemand.Season season);

    List<CropDemand> findBySeasonAndYear(
            CropDemand.Season season,
            Integer year
    );

    List<CropDemand> findBySeasonAndYearAndStatus(
            CropDemand.Season season,
            Integer year,
            CropDemand.DemandStatus status
    );

    long countBySeasonAndYear(
            CropDemand.Season season,
            Integer year
    );

    // ================= STATUS =================
    List<CropDemand> findByStatus(CropDemand.DemandStatus status);

    long countByStatus(CropDemand.DemandStatus status);

    long countBySeasonAndYearAndStatus(
            CropDemand.Season season,
            Integer year,
            CropDemand.DemandStatus status
    );

    // ================= CROP =================
    List<CropDemand> findByCropType(String cropType);

    List<CropDemand> findByCropTypeAndSeasonAndYear(
            String cropType,
            CropDemand.Season season,
            Integer year
    );

    // ================= CONFIDENCE =================
    List<CropDemand> findByConfidenceScoreLessThan(BigDecimal threshold);

    @Query("""
        SELECT d FROM CropDemand d
        WHERE d.confidenceScore < :threshold
        AND d.status = :status
    """)
    List<CropDemand> findLowConfidenceDemands(
            @Param("threshold") BigDecimal threshold,
            @Param("status") CropDemand.DemandStatus status
    );

    // ================= AGGREGATION =================
    @Query("""
        SELECT SUM(d.plannedAreaAcres)
        FROM CropDemand d
        WHERE d.season = :season
        AND d.year = :year
        AND d.status = :status
    """)
    BigDecimal getTotalPlannedAreaBySeasonAndYear(
            @Param("season") CropDemand.Season season,
            @Param("year") Integer year,
            @Param("status") CropDemand.DemandStatus status
    );

    @Query("""
        SELECT d.cropType,
               COUNT(d),
               SUM(d.plannedAreaAcres)
        FROM CropDemand d
        WHERE d.season = :season
        AND d.year = :year
        AND d.status = :status
        GROUP BY d.cropType
    """)
    List<Object[]> getCropWiseStatistics(
            @Param("season") CropDemand.Season season,
            @Param("year") Integer year,
            @Param("status") CropDemand.DemandStatus status
    );

    // ================= PROCUREMENT =================
    // FIX: Removed the buggy 'includedInProcurement' check.
    // The 'status' enum alone safely manages the workflow!
    @Query("""
        SELECT d FROM CropDemand d
        WHERE d.season = :season
        AND d.year = :year
        AND d.status = :status
    """)
    List<CropDemand> findPendingForProcurement(
            @Param("season") CropDemand.Season season,
            @Param("year") Integer year,
            @Param("status") CropDemand.DemandStatus status
    );

    // ================= SEARCH =================
    @Query("""
        SELECT d FROM CropDemand d
        WHERE (:season IS NULL OR d.season = :season)
        AND (:year IS NULL OR d.year = :year)
        AND (:status IS NULL OR d.status = :status)
        AND (:cropType IS NULL OR d.cropType = :cropType)
        ORDER BY d.createdAt DESC
    """)
    List<CropDemand> searchDemands(
            @Param("season") CropDemand.Season season,
            @Param("year") Integer year,
            @Param("status") CropDemand.DemandStatus status,
            @Param("cropType") String cropType
    );

    // ================= DASHBOARD =================
    @Query("""
        SELECT COUNT(d),
               SUM(d.plannedAreaAcres),
               AVG(d.confidenceScore),
               SUM(d.estimatedCostInr)
        FROM CropDemand d
        WHERE d.season = :season
        AND d.year = :year
        AND d.status = :status
    """)
    Object[] getDashboardSummary(
            @Param("season") CropDemand.Season season,
            @Param("year") Integer year,
            @Param("status") CropDemand.DemandStatus status
    );

    @Query("""
        SELECT d FROM CropDemand d
        WHERE d.createdAt >= :since
        ORDER BY d.createdAt DESC
    """)
    List<CropDemand> getRecentActivity(
            @Param("since") LocalDateTime since
    );
}