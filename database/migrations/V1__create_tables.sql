

-- ============================================================================
-- 1. FARMERS TABLE
-- ============================================================================

USE fpo_demand_db;

CREATE TABLE IF NOT EXISTS farmers (
                                       id BIGINT AUTO_INCREMENT PRIMARY KEY,


                                       name VARCHAR(100) NOT NULL,
                                       phone_number VARCHAR(15) NOT NULL UNIQUE,
                                       email VARCHAR(100),
                                       whatsapp_number VARCHAR(15),


                                       fpo_id BIGINT NOT NULL,
                                       fpo_name VARCHAR(200),


                                       total_land_area_acres DECIMAL(10, 2) NOT NULL,
                                       irrigated_area_acres DECIMAL(10, 2),
                                       soil_type VARCHAR(50),


                                       latitude DECIMAL(10, 7),
                                       longitude DECIMAL(10, 7),
                                       village VARCHAR(100),
                                       district VARCHAR(100),
                                       state VARCHAR(100),
                                       pincode VARCHAR(10),


                                       preferred_language VARCHAR(20) DEFAULT 'HINDI',
                                       preferred_communication_channel VARCHAR(20) DEFAULT 'WHATSAPP',
                                       opt_in_notifications BOOLEAN DEFAULT TRUE,


                                       last_contacted_at DATETIME,
                                       total_interactions INT DEFAULT 0,
                                       response_rate DECIMAL(5, 2) DEFAULT 0.00,


                                       status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
                                       registration_date DATETIME,
                                       created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                       updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,


                                       INDEX idx_phone (phone_number),
                                       INDEX idx_fpo (fpo_id),
                                       INDEX idx_location (latitude, longitude),
                                       INDEX idx_village (village),
                                       INDEX idx_district (district),
                                       INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 2. CROP DEMANDS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS crop_demands (
                                            id BIGINT AUTO_INCREMENT PRIMARY KEY,


                                            farmer_id BIGINT NOT NULL,


                                            crop_type VARCHAR(100) NOT NULL,
                                            crop_variety VARCHAR(100),
                                            planned_area_acres DECIMAL(10, 2) NOT NULL,


                                            season VARCHAR(20) NOT NULL,
                                            year INT NOT NULL,


                                            seed_quantity_kg DECIMAL(10, 2),
                                            fertilizer_urea_kg DECIMAL(10, 2),
                                            fertilizer_dap_kg DECIMAL(10, 2),
                                            fertilizer_potash_kg DECIMAL(10, 2),
                                            pesticide_requirement_liters DECIMAL(10, 2),
                                            estimated_cost_inr DECIMAL(12, 2),


                                            data_source VARCHAR(30) NOT NULL DEFAULT 'AGENT_SURVEY',
                                            conversation_id VARCHAR(100),
                                            confidence_score DECIMAL(5, 2),
                                            raw_response TEXT,


                                            status VARCHAR(20) NOT NULL DEFAULT 'DRAFT',
                                            validated_by_admin BOOLEAN DEFAULT FALSE,
                                            admin_notes TEXT,


                                            included_in_procurement BOOLEAN DEFAULT FALSE,
                                            procurement_order_id BIGINT,


                                            survey_completed_at DATETIME,
                                            created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,


                                            FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE,


                                            INDEX idx_farmer (farmer_id),
                                            INDEX idx_season_year (season, year),
                                            INDEX idx_crop (crop_type),
                                            INDEX idx_status (status),
                                            INDEX idx_procurement (included_in_procurement)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 3. PROCUREMENT ORDERS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS procurement_orders (
                                                  id BIGINT AUTO_INCREMENT PRIMARY KEY,


                                                  order_number VARCHAR(50) NOT NULL UNIQUE,
                                                  fpo_id BIGINT NOT NULL,
                                                  fpo_name VARCHAR(200),


                                                  season VARCHAR(20) NOT NULL,
                                                  year INT NOT NULL,


                                                  total_farmers INT DEFAULT 0,
                                                  total_area_acres DECIMAL(12, 2) DEFAULT 0.00,
                                                  total_seed_kg DECIMAL(12, 2) DEFAULT 0.00,
                                                  total_fertilizer_urea_kg DECIMAL(12, 2) DEFAULT 0.00,
                                                  total_fertilizer_dap_kg DECIMAL(12, 2) DEFAULT 0.00,
                                                  total_fertilizer_potash_kg DECIMAL(12, 2) DEFAULT 0.00,
                                                  total_pesticide_liters DECIMAL(12, 2) DEFAULT 0.00,


                                                  estimated_total_cost_inr DECIMAL(15, 2) DEFAULT 0.00,
                                                  actual_procurement_cost_inr DECIMAL(15, 2),
                                                  savings_amount_inr DECIMAL(15, 2),
                                                  savings_percentage DECIMAL(5, 2),


                                                  supplier_name VARCHAR(200),
                                                  supplier_contact VARCHAR(15),
                                                  supplier_email VARCHAR(100),
                                                  supplier_quotes JSON,
                                                  selected_supplier_id BIGINT,


                                                  status VARCHAR(30) NOT NULL DEFAULT 'DRAFT',
                                                  generated_by_agent BOOLEAN DEFAULT TRUE,
                                                  agent_recommendation TEXT,
                                                  approved_by VARCHAR(100),
                                                  approved_at DATETIME,


                                                  expected_delivery_date DATETIME,
                                                  actual_delivery_date DATETIME,
                                                  delivery_address TEXT,
                                                  delivery_notes TEXT,


                                                  received_quantity_match BOOLEAN,
                                                  quality_check_passed BOOLEAN,
                                                  inventory_updated BOOLEAN DEFAULT FALSE,


                                                  fulfillment_rate DECIMAL(5, 2),
                                                  farmer_satisfaction_score DECIMAL(3, 2),


                                                  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,


                                                  INDEX idx_fpo (fpo_id),
                                                  INDEX idx_season_year (season, year),
                                                  INDEX idx_status (status),
                                                  INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 4. PROCUREMENT ITEMS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS procurement_items (
                                                 id BIGINT AUTO_INCREMENT PRIMARY KEY,


                                                 procurement_order_id BIGINT NOT NULL,


                                                 item_type VARCHAR(30) NOT NULL,
                                                 item_name VARCHAR(200) NOT NULL,
                                                 crop_type VARCHAR(100),
                                                 brand VARCHAR(100),
                                                 specification TEXT,


                                                 quantity DECIMAL(12, 2) NOT NULL,
                                                 unit VARCHAR(20) NOT NULL,
                                                 ordered_quantity DECIMAL(12, 2),
                                                 received_quantity DECIMAL(12, 2),


                                                 unit_price_inr DECIMAL(10, 2) NOT NULL,
                                                 total_price_inr DECIMAL(15, 2),
                                                 market_price_inr DECIMAL(10, 2),
                                                 discount_percentage DECIMAL(5, 2),
                                                 tax_percentage DECIMAL(5, 2),
                                                 final_price_inr DECIMAL(15, 2),


                                                 supplier_name VARCHAR(200),
                                                 supplier_sku VARCHAR(100),


                                                 quality_grade VARCHAR(50),
                                                 certification VARCHAR(100),
                                                 batch_number VARCHAR(100),
                                                 expiry_date DATETIME,


                                                 status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
                                                 notes TEXT,


                                                 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                                                 updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,


                                                 FOREIGN KEY (procurement_order_id) REFERENCES procurement_orders(id) ON DELETE CASCADE,


                                                 INDEX idx_order (procurement_order_id),
                                                 INDEX idx_item_type (item_type, crop_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 5. FARMER INTERACTIONS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS farmer_interactions (
                                                   id BIGINT AUTO_INCREMENT PRIMARY KEY,


                                                   farmer_id BIGINT NOT NULL,


                                                   conversation_id VARCHAR(100) NOT NULL,
                                                   interaction_type VARCHAR(30) NOT NULL,
                                                   channel VARCHAR(20) NOT NULL,
                                                   direction VARCHAR(10) NOT NULL,


                                                   message_content TEXT,
                                                   agent_message TEXT,
                                                   farmer_response TEXT,


                                                   agent_id VARCHAR(100),
                                                   agent_type VARCHAR(50),


                                                   detected_intent VARCHAR(100),
                                                   intent_confidence DECIMAL(5, 2),
                                                   sentiment VARCHAR(20),
                                                   language_used VARCHAR(20),


                                                   farmer_responded BOOLEAN DEFAULT FALSE,
                                                   response_time_seconds INT,
                                                   interaction_status VARCHAR(20) NOT NULL DEFAULT 'INITIATED',


                                                   crop_demand_id BIGINT,


                                                   message_id VARCHAR(100),
                                                   delivery_status VARCHAR(30),
                                                   delivery_timestamp DATETIME,
                                                   read_timestamp DATETIME,


                                                   error_occurred BOOLEAN DEFAULT FALSE,
                                                   error_message TEXT,


                                                   metadata JSON,
                                                   created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,


                                                   FOREIGN KEY (farmer_id) REFERENCES farmers(id) ON DELETE CASCADE,
                                                   FOREIGN KEY (crop_demand_id) REFERENCES crop_demands(id) ON DELETE SET NULL,


                                                   INDEX idx_farmer (farmer_id),
                                                   INDEX idx_conversation (conversation_id),
                                                   INDEX idx_channel (channel),
                                                   INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- 6. ADD FOREIGN KEY TO CROP_DEMANDS (procurement_order_id)
-- ============================================================================
ALTER TABLE crop_demands
    ADD CONSTRAINT fk_crop_demands_procurement
        FOREIGN KEY (procurement_order_id) REFERENCES procurement_orders(id) ON DELETE SET NULL;

-- ============================================================================
-- VIEWS FOR ANALYTICS
-- ============================================================================

-- View: Active Farmers Summary
CREATE OR REPLACE VIEW v_active_farmers_summary AS
SELECT
    f.fpo_id,
    f.fpo_name,
    COUNT(*) as total_farmers,
    SUM(f.total_land_area_acres) as total_land_area,
    AVG(f.response_rate) as avg_response_rate
FROM farmers f
WHERE f.status = 'ACTIVE'
GROUP BY f.fpo_id, f.fpo_name;

-- View: Demand Summary by Season
CREATE OR REPLACE VIEW v_demand_summary_by_season AS
SELECT
    cd.season,
    cd.year,
    cd.crop_type,
    COUNT(*) as farmer_count,
    SUM(cd.planned_area_acres) as total_area,
    SUM(cd.seed_quantity_kg) as total_seeds,
    SUM(cd.fertilizer_urea_kg) as total_urea,
    SUM(cd.fertilizer_dap_kg) as total_dap
FROM crop_demands cd
WHERE cd.status = 'VALIDATED'
GROUP BY cd.season, cd.year, cd.crop_type;

-- View: Procurement Performance
CREATE OR REPLACE VIEW v_procurement_performance AS
SELECT
    po.id,
    po.order_number,
    po.fpo_name,
    po.season,
    po.year,
    po.status,
    po.total_farmers,
    po.estimated_total_cost_inr,
    po.actual_procurement_cost_inr,
    po.savings_amount_inr,
    po.savings_percentage,
    DATEDIFF(po.actual_delivery_date, po.expected_delivery_date) as delivery_delay_days
FROM procurement_orders po;

-- ============================================================================
-- TRIGGERS FOR AUDIT AND AUTOMATION
-- ============================================================================

-- Trigger: Auto-update procurement order aggregates
DELIMITER //
CREATE TRIGGER trg_update_procurement_totals
    AFTER INSERT ON procurement_items
    FOR EACH ROW
BEGIN
    UPDATE procurement_orders
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.procurement_order_id;
END//
DELIMITER ;

-- ============================================================================
-- INITIAL DATA VALIDATION CONSTRAINTS
-- ============================================================================

ALTER TABLE farmers
    ADD CONSTRAINT chk_land_area CHECK (total_land_area_acres > 0),
    ADD CONSTRAINT chk_latitude CHECK (latitude BETWEEN -90 AND 90),
    ADD CONSTRAINT chk_longitude CHECK (longitude BETWEEN -180 AND 180);

ALTER TABLE crop_demands
    ADD CONSTRAINT chk_planned_area CHECK (planned_area_acres > 0),
    ADD CONSTRAINT chk_confidence CHECK (confidence_score BETWEEN 0 AND 1);
