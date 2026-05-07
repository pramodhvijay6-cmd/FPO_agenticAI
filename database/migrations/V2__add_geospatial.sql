-- Flyway Migration V2: Add Geospatial Features
-- Author: System
-- Date: 2025-01-31
-- Description: Adds spatial indexes and helper functions for geospatial queries

-- ============================================================================
-- 1. ADD SPATIAL POINT COLUMN FOR OPTIMIZED GEOSPATIAL QUERIES
-- ============================================================================

-- Add geometry column for farmer locations
ALTER TABLE farmers
    MODIFY location POINT NOT NULL;

CREATE SPATIAL INDEX idx_farmer_location
    ON farmers(location);

-- Update existing records to populate location from lat/lng
UPDATE farmers
SET location = POINT(longitude, latitude)
WHERE latitude IS NOT NULL AND longitude IS NOT NULL;



-- ============================================================================
-- 2. STORED PROCEDURES FOR GEOSPATIAL OPERATIONS
-- ============================================================================

-- Procedure: Find farmers within radius (optimized with spatial index)
DELIMITER //
CREATE PROCEDURE sp_find_farmers_within_radius(
    IN p_latitude DECIMAL(10, 7),
    IN p_longitude DECIMAL(10, 7),
    IN p_radius_km DOUBLE
)
BEGIN
    DECLARE center_point POINT;
    SET center_point = POINT(p_longitude, p_latitude);

    SELECT
        f.*,
        ST_Distance_Sphere(f.location, center_point) / 1000 as distance_km
    FROM farmers f
    WHERE f.location IS NOT NULL
      AND ST_Distance_Sphere(f.location, center_point) / 1000 <= p_radius_km
    ORDER BY distance_km;
END//
DELIMITER ;

-- Procedure: Get farmer clusters by region
DELIMITER //
CREATE PROCEDURE sp_get_farmer_clusters_by_district()
BEGIN
    SELECT
        district,
        state,
        COUNT(*) as farmer_count,
        SUM(total_land_area_acres) as total_land,
        AVG(latitude) as center_lat,
        AVG(longitude) as center_lng
    FROM farmers
    WHERE status = 'ACTIVE'
      AND latitude IS NOT NULL
      AND longitude IS NOT NULL
    GROUP BY district, state
    HAVING farmer_count >= 5
    ORDER BY farmer_count DESC;
END//
DELIMITER ;

-- ============================================================================
-- 3. HELPER FUNCTIONS
-- ============================================================================

-- Function: Calculate distance between two points in kilometers
DELIMITER //
CREATE FUNCTION fn_calculate_distance_km(
    lat1 DECIMAL(10, 7),
    lng1 DECIMAL(10, 7),
    lat2 DECIMAL(10, 7),
    lng2 DECIMAL(10, 7)
)
    RETURNS DOUBLE
    DETERMINISTIC
BEGIN
    DECLARE point1 POINT;
    DECLARE point2 POINT;

    SET point1 = POINT(lng1, lat1);
    SET point2 = POINT(lng2, lat2);

    RETURN ST_Distance_Sphere(point1, point2) / 1000;
END//
DELIMITER ;

-- ============================================================================
-- 4. ADDITIONAL INDEXES FOR LOCATION-BASED QUERIES
-- ============================================================================

-- Composite index for village-based queries
CREATE INDEX idx_village_status ON farmers(village, status);

-- Composite index for district-based aggregations
CREATE INDEX idx_district_state ON farmers(district, state);

-- Index for pincode searches
CREATE INDEX idx_pincode ON farmers(pincode);

-- ============================================================================
-- 5. UPDATED VIEWS WITH GEOSPATIAL DATA
-- ============================================================================

-- View: Regional Distribution
CREATE OR REPLACE VIEW v_regional_distribution AS
SELECT
    state,
    district,
    village,
    COUNT(*) as farmer_count,
    SUM(total_land_area_acres) as total_land,
    AVG(response_rate) as avg_response_rate,
    COUNT(CASE WHEN status = 'ACTIVE' THEN 1 END) as active_farmers
FROM farmers
GROUP BY state, district, village
ORDER BY farmer_count DESC;

-- View: FPO Geographic Coverage
CREATE OR REPLACE VIEW v_fpo_geographic_coverage AS
SELECT
    fpo_id,
    fpo_name,
    COUNT(DISTINCT state) as states_covered,
    COUNT(DISTINCT district) as districts_covered,
    COUNT(DISTINCT village) as villages_covered,
    COUNT(*) as total_farmers
FROM farmers
WHERE status = 'ACTIVE'
GROUP BY fpo_id, fpo_name;

-- ============================================================================
-- 6. TRIGGER TO AUTO-UPDATE LOCATION POINT
-- ============================================================================

-- Trigger: Update location point when latitude/longitude changes
DELIMITER //
CREATE TRIGGER trg_update_farmer_location
    BEFORE UPDATE ON farmers
    FOR EACH ROW
BEGIN
    IF NEW.latitude IS NOT NULL AND NEW.longitude IS NOT NULL THEN
        SET NEW.location = POINT(NEW.longitude, NEW.latitude);
    END IF;
END//
DELIMITER ;

-- Trigger: Set location point on insert
DELIMITER //
CREATE TRIGGER trg_insert_farmer_location
    BEFORE INSERT ON farmers
    FOR EACH ROW
BEGIN
    IF NEW.latitude IS NOT NULL AND NEW.longitude IS NOT NULL THEN
        SET NEW.location = POINT(NEW.longitude, NEW.latitude);
    END IF;
END//
DELIMITER ;

-- ============================================================================
-- 7. INDEXES FOR PERFORMANCE OPTIMIZATION
-- ============================================================================

-- Index for time-based queries on interactions
CREATE INDEX idx_interaction_date ON farmer_interactions(created_at, farmer_id);

-- Index for demand analysis by crop and season
CREATE INDEX idx_demand_crop_season ON crop_demands(crop_type, season, year, status);

-- Index for procurement order status tracking
CREATE INDEX idx_procurement_status_date ON procurement_orders(status, created_at);

-- Composite index for farmer engagement queries
CREATE INDEX idx_farmer_engagement ON farmers(status, response_rate, last_contacted_at);

