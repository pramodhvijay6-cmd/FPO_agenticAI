-- Sample Data for FPO Demand Forecasting System
-- This file contains test data for development and demonstration

-- ============================================================================
-- 1. SAMPLE FARMERS DATA
-- ============================================================================

-- FPO 1: Maharashtra Cotton Farmers
INSERT INTO farmers (name, phone_number, email, whatsapp_number, fpo_id, fpo_name,
                     total_land_area_acres, irrigated_area_acres, soil_type,
                     latitude, longitude, village, district, state, pincode,
                     preferred_language, preferred_communication_channel, registration_date, status)
VALUES
    ('Ram Kumar Patil', '+919966899927', 'ram.patil@example.com', '+919876543210',
     1, 'Maharashtra Cotton FPO', 5.0, 3.0, 'Black Cotton Soil',
     19.7515, 75.7139, 'Rampur', 'Aurangabad', 'Maharashtra', '431001',
     'MARATHI', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Suresh Deshmukh', '+919966899920', NULL, '+919876543211',
     1, 'Maharashtra Cotton FPO', 8.0, 5.0, 'Black Cotton Soil',
     19.7550, 75.7200, 'Rampur', 'Aurangabad', 'Maharashtra', '431001',
     'MARATHI', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Ganesh Jadhav', '+918667508688', NULL, '+919876543212',
     1, 'Maharashtra Cotton FPO', 3.5, 2.0, 'Red Soil',
     19.7600, 75.7250, 'Shivpur', 'Aurangabad', 'Maharashtra', '431002',
     'MARATHI', 'SMS', NOW(), 'ACTIVE'),

    ('Prakash Bhosale', '+919876543213', NULL, '+919876543213',
     1, 'Maharashtra Cotton FPO', 6.0, 4.0, 'Black Cotton Soil',
     19.7450, 75.7100, 'Rampur', 'Aurangabad', 'Maharashtra', '431001',
     'MARATHI', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Vijay More', '+919876543214', NULL, '+919876543214',
     1, 'Maharashtra Cotton FPO', 4.5, 3.0, 'Loamy Soil',
     19.7580, 75.7180, 'Rampur', 'Aurangabad', 'Maharashtra', '431001',
     'MARATHI', 'VOICE_CALL', NOW(), 'ACTIVE');

-- FPO 2: Punjab Wheat Farmers
INSERT INTO farmers (name, phone_number, whatsapp_number, fpo_id, fpo_name,
                     total_land_area_acres, irrigated_area_acres, soil_type,
                     latitude, longitude, village, district, state, pincode,
                     preferred_language, preferred_communication_channel, registration_date, status)
VALUES
    ('Harpreet Singh', '+919876543220', '+919876543220',
     2, 'Punjab Wheat FPO', 10.0, 10.0, 'Alluvial Soil',
     30.9010, 75.8573, 'Khanna', 'Ludhiana', 'Punjab', '141401',
     'PUNJABI', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Gurpreet Kaur', '+919876543221', '+919876543221',
     2, 'Punjab Wheat FPO', 7.0, 7.0, 'Alluvial Soil',
     30.9050, 75.8600, 'Khanna', 'Ludhiana', 'Punjab', '141401',
     'PUNJABI', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Jaswinder Singh', '+919876543222', '+919876543222',
     2, 'Punjab Wheat FPO', 12.0, 12.0, 'Alluvial Soil',
     30.9100, 75.8650, 'Raikot', 'Ludhiana', 'Punjab', '141109',
     'PUNJABI', 'SMS', NOW(), 'ACTIVE');

-- FPO 3: Tamil Nadu Rice Farmers
INSERT INTO farmers (name, phone_number, whatsapp_number, fpo_id, fpo_name,
                     total_land_area_acres, irrigated_area_acres, soil_type,
                     latitude, longitude, village, district, state, pincode,
                     preferred_language, preferred_communication_channel, registration_date, status)
VALUES
    ('Murugan Subramanian', '+919876543230', '+919876543230',
     3, 'Tamil Nadu Rice FPO', 4.0, 4.0, 'Clay Loam',
     10.7905, 78.7047, 'Thanjavur', 'Thanjavur', 'Tamil Nadu', '613001',
     'TAMIL', 'WHATSAPP', NOW(), 'ACTIVE'),

    ('Selvam Raja', '+919876543231', '+919876543231',
     3, 'Tamil Nadu Rice FPO', 5.5, 5.5, 'Clay Loam',
     10.7950, 78.7100, 'Thanjavur', 'Thanjavur', 'Tamil Nadu', '613001',
     'TAMIL', 'WHATSAPP', NOW(), 'ACTIVE');

-- ============================================================================
-- 2. SAMPLE CROP DEMANDS DATA (Kharif 2025)
-- ============================================================================

-- Cotton demands from Maharashtra FPO
INSERT INTO crop_demands (farmer_id, crop_type, crop_variety, planned_area_acres,
                          season, year, seed_quantity_kg, fertilizer_urea_kg, fertilizer_dap_kg,
                          fertilizer_potash_kg, pesticide_requirement_liters, estimated_cost_inr,
                          data_source, confidence_score, status, validated_by_admin, survey_completed_at)
VALUES
    (1, 'Cotton', 'Bt Cotton Hybrid', 3.0, 'KHARIF', 2025, 6.0, 60.0, 45.0, 30.0, 9.0, 25000.00,
     'AGENT_SURVEY', 0.92, 'VALIDATED', TRUE, NOW()),

    (2, 'Cotton', 'Bt Cotton Hybrid', 5.0, 'KHARIF', 2025, 10.0, 100.0, 75.0, 50.0, 15.0, 42000.00,
     'AGENT_SURVEY', 0.88, 'VALIDATED', TRUE, NOW()),

    (3, 'Cotton', 'Bt Cotton', 2.5, 'KHARIF', 2025, 5.0, 50.0, 37.5, 25.0, 7.5, 21000.00,
     'AGENT_SURVEY', 0.85, 'VALIDATED', TRUE, NOW()),

    (4, 'Cotton', 'Bt Cotton Hybrid', 4.0, 'KHARIF', 2025, 8.0, 80.0, 60.0, 40.0, 12.0, 33000.00,
     'AGENT_SURVEY', 0.90, 'SUBMITTED', FALSE, NOW()),

    (5, 'Maize', 'Hybrid Maize', 3.0, 'KHARIF', 2025, 45.0, 90.0, 67.5, 45.0, 6.0, 22000.00,
     'AGENT_SURVEY', 0.87, 'VALIDATED', TRUE, NOW());

-- Wheat demands from Punjab FPO (Rabi season)
INSERT INTO crop_demands (farmer_id, crop_type, crop_variety, planned_area_acres,
                          season, year, seed_quantity_kg, fertilizer_urea_kg, fertilizer_dap_kg,
                          fertilizer_potash_kg, pesticide_requirement_liters, estimated_cost_inr,
                          data_source, confidence_score, status, validated_by_admin, survey_completed_at)
VALUES
    (6, 'Wheat', 'HD-2967', 8.0, 'RABI', 2025, 400.0, 320.0, 240.0, 160.0, 16.0, 45000.00,
     'AGENT_SURVEY', 0.95, 'VALIDATED', TRUE, NOW()),

    (7, 'Wheat', 'PBW-343', 6.0, 'RABI', 2025, 300.0, 240.0, 180.0, 120.0, 12.0, 34000.00,
     'AGENT_SURVEY', 0.91, 'VALIDATED', TRUE, NOW());

-- Rice demands from Tamil Nadu FPO
INSERT INTO crop_demands (farmer_id, crop_type, crop_variety, planned_area_acres,
                          season, year, seed_quantity_kg, fertilizer_urea_kg, fertilizer_dap_kg,
                          fertilizer_potash_kg, pesticide_requirement_liters, estimated_cost_inr,
                          data_source, confidence_score, status, validated_by_admin, survey_completed_at)
VALUES
    (9, 'Rice', 'IR-64', 4.0, 'KHARIF', 2025, 80.0, 160.0, 120.0, 80.0, 12.0, 28000.00,
     'AGENT_SURVEY', 0.93, 'VALIDATED', TRUE, NOW()),

    (10, 'Rice', 'Ponni', 5.0, 'KHARIF', 2025, 100.0, 200.0, 150.0, 100.0, 15.0, 35000.00,
     'AGENT_SURVEY', 0.89, 'VALIDATED', TRUE, NOW());

-- ============================================================================
-- 3. SAMPLE PROCUREMENT ORDER
-- ============================================================================

-- Procurement order for Maharashtra Cotton FPO - Kharif 2025
INSERT INTO procurement_orders (order_number, fpo_id, fpo_name, season, year,
                                total_farmers, total_area_acres, total_seed_kg, total_fertilizer_urea_kg,
                                total_fertilizer_dap_kg, total_fertilizer_potash_kg, total_pesticide_liters,
                                estimated_total_cost_inr, status, generated_by_agent, created_at)
VALUES
    ('PO-2025-KHARIF-001', 1, 'Maharashtra Cotton FPO', 'KHARIF', 2025,
     4, 14.5, 29.0, 290.0, 217.5, 145.0, 43.5, 121000.00,
     'DRAFT', TRUE, NOW());

-- Link validated demands to this procurement order
UPDATE crop_demands
SET procurement_order_id = 1, included_in_procurement = TRUE
WHERE id IN (1, 2, 3, 5);

-- ============================================================================
-- 4. SAMPLE PROCUREMENT ITEMS
-- ============================================================================

INSERT INTO procurement_items (procurement_order_id, item_type, item_name,
                               crop_type, brand, quantity, unit, unit_price_inr, total_price_inr,
                               market_price_inr, status)
VALUES
    (1, 'SEED', 'Bt Cotton Hybrid Seeds', 'Cotton', 'Mahyco', 29.0, 'kg',
     800.00, 23200.00, 850.00, 'PENDING'),

    (1, 'FERTILIZER_UREA', 'Urea Fertilizer', 'Cotton', 'IFFCO', 290.0, 'kg',
     6.50, 1885.00, 7.00, 'PENDING'),

    (1, 'FERTILIZER_DAP', 'DAP Fertilizer', 'Cotton', 'IFFCO', 217.5, 'kg',
     27.00, 5872.50, 28.00, 'PENDING'),

    (1, 'FERTILIZER_POTASH', 'Potash (MOP)', 'Cotton', 'Coromandel', 145.0, 'kg',
     18.00, 2610.00, 19.00, 'PENDING'),

    (1, 'PESTICIDE', 'Cotton Pesticide', 'Cotton', 'Bayer', 43.5, 'liters',
     450.00, 19575.00, 475.00, 'PENDING');

-- ============================================================================
-- 5. SAMPLE FARMER INTERACTIONS
-- ============================================================================

-- Outreach agent interactions
INSERT INTO farmer_interactions (farmer_id, conversation_id, interaction_type,
                                 channel, direction, agent_message, farmer_response, agent_id, agent_type,
                                 detected_intent, language_used, farmer_responded, interaction_status)
VALUES
    (1, 'conv-001', 'SURVEY_OUTREACH', 'WHATSAPP', 'OUTBOUND',
     'नमस्ते राम जी, आप इस खरीफ सीजन में कौन सी फसल लगाने की योजना बना रहे हैं?',
     'कपास 3 एकड़ में लगाऊंगा',
     'agent-outreach-001', 'OUTREACH_AGENT',
     'CROP_PLANNING', 'MARATHI', TRUE, 'RESPONDED'),

    (2, 'conv-002', 'SURVEY_OUTREACH', 'WHATSAPP', 'OUTBOUND',
     'नमस्ते सुरेश जी, खरीफ 2025 के लिए आपकी फसल योजना क्या है?',
     'मैं 5 एकड़ में बीटी कॉटन लगाना चाहता हूं',
     'agent-outreach-001', 'OUTREACH_AGENT',
     'CROP_PLANNING', 'MARATHI', TRUE, 'RESPONDED'),

    (6, 'conv-003', 'SURVEY_OUTREACH', 'WHATSAPP', 'OUTBOUND',
     'Sat Sri Akal Harpreet ji, Rabi season vich tussi ki lagaaoge?',
     'Main 8 acre vich kanak lagaavanga',
     'agent-outreach-002', 'OUTREACH_AGENT',
     'CROP_PLANNING', 'PUNJABI', TRUE, 'RESPONDED');

-- Update farmer interaction stats
UPDATE farmers SET total_interactions = 1, response_rate = 100.00, last_contacted_at = NOW()
WHERE id IN (1, 2, 6);

-- ============================================================================
-- 6. UPDATE STATISTICS
-- ============================================================================

-- Update procurement order totals (manually for seed data)
UPDATE procurement_orders SET
                              total_seed_kg = (SELECT SUM(quantity) FROM procurement_items WHERE procurement_order_id = 1 AND item_type = 'SEED'),
                              total_fertilizer_urea_kg = (SELECT SUM(quantity) FROM procurement_items WHERE procurement_order_id = 1 AND item_type = 'FERTILIZER_UREA'),
                              total_fertilizer_dap_kg = (SELECT SUM(quantity) FROM procurement_items WHERE procurement_order_id = 1 AND item_type = 'FERTILIZER_DAP')
WHERE id = 1;

-- ============================================================================
-- VERIFICATION QUERIES (for testing)
-- ============================================================================

-- Verify farmers
-- SELECT COUNT(*) as total_farmers, status FROM farmers GROUP BY status;

-- Verify demands
-- SELECT season, year, COUNT(*) as total_demands, SUM(planned_area_acres) as total_area
-- FROM crop_demands GROUP BY season, year;

-- Verify procurement
-- SELECT * FROM procurement_orders;

-- Verify geospatial data
-- SELECT name, village, latitude, longitude FROM farmers WHERE latitude IS NOT NULL;
