"""
Precision Demand Calculator - 2026 Agricultural Engine
Computes input requirements using soil-specific adjustments and variety multipliers.
Used by Forecasting and Procurement Agents for decision support.
"""

import json
import os
import logging
from typing import Dict, Optional, List
from dataclasses import dataclass

logger = logging.getLogger("DemandCalculator")

@dataclass
class DemandCalculation:
    """Standardized output for Java Backend integration."""
    seed_quantity_kg: float
    estimated_cost_inr: float
    crop_type: str
    area_acres: float
    soil_type: str
    variety: str = "Standard"
    
    # Dynamic Itemized Data (The new source of truth)
    itemized_quantities: Dict[str, float] = None
    itemized_costs: Dict[str, float] = None
    reasoning: List[str] = None
    breakdown: Dict[str, float] = None
    
    # High-Fidelity Advisory Fields
    seed_treatment: str = None
    herbicides: Dict[str, str] = None
    specific_pesticides: Dict[str, str] = None
    fertilizer_splits: Dict[str, any] = None

    # Legacy Fallback Fields (Maintained for Backend Compatibility)
    fertilizer_urea_kg: float = 0.0
    fertilizer_dap_kg: float = 0.0
    fertilizer_potash_kg: float = 0.0
    pesticide_requirement_liters: float = 0.0

class DemandCalculator:
    """
    The mathematical heart of the FPO system.
    Translates land area and crop type into physical input quantities.
    """
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(current_dir, 'crop_config.json')

        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            self.crops = self.config.get('crops', {})
            self.soil_adjustments = self.config.get('soil_adjustments', {})
            self.input_costs = self.config.get('input_costs', {
                'seeds': {},
                'fertilizers': {'urea_per_kg': 6, 'dap_per_kg': 27, 'potash_per_kg': 34},
                'pesticides': {'per_liter': 500}
            })
        except Exception as e:
            logger.error(f"Failed to load crop configuration: {e}")
            raise

    # --- NEW METHOD ADDED HERE ---
    def get_supported_crops(self) -> List[str]:
        """
        Returns a list of crop names the system is configured to calculate.
        Used by the AnomalyAgent to validate farmer intent.
        """
        return list(self.crops.keys())

    def calculate(
            self,
            crop_type: str,
            area_acres: float,
            soil_type: str = "Loamy Soil",
            crop_variety: Optional[str] = None
    ) -> DemandCalculation:
        """
        Performs precision calculation for a single farmer's demand.
        Adjusts for soil quality and seed variety.
        """
        if crop_type not in self.crops:
            logger.warning(f"Crop '{crop_type}' not found in configuration. Falling back to 'Rice' safely.")
            # Use 'Rice' as safest primary default if General is missing
            crop_type = "Rice" if "Rice" in self.crops else list(self.crops.keys())[0]

        crop_data = self.crops[crop_type]
        detailed = crop_data.get('detailed_recommendations', {})
        variety_name = crop_variety if crop_variety in crop_data.get('seed_varieties', {}) else "Standard"
        variety_cfg = crop_data.get('seed_varieties', {}).get(variety_name, {})

        # 1. Detect Calculation Mode & Seed Rate
        is_high_fid = bool(detailed)
        
        if is_high_fid:
            if crop_type == "Rice" and "dsr" in (crop_variety or "").lower():
                base_seed = detailed.get('seed_rate_dsr', 11.0)
                variety_name = f"{variety_name} (DSR)"
            elif crop_type == "Rice":
                base_seed = detailed.get('seed_rate_transplanted', 20.0)
                variety_name = f"{variety_name} (Transplanted)"
            else:
                base_seed = detailed.get('seed_rate', 40.0)
            
            # Map configuration-driven fertilizers
            fert_detail = detailed.get('fertilizers', {})
            fert_map = fert_detail.get('basal', {})
            # Add urea from splits to the map for total tracking
            splits = fert_detail.get('top_dressing', [])
            total_urea = sum(s.get('Urea', 0) for s in splits)
            if total_urea > 0:
                fert_map['Urea'] = total_urea
        else:
            # Legacy branch
            input_cfg = crop_data.get('base_input_config', {})
            base_seed = input_cfg.get('seed_rate_per_acre', 50)
            seed_mult = variety_cfg.get('seed_rate_multiplier', 1.0)
            base_seed *= seed_mult
            fert_map = input_cfg.get('fertilizers', {})
            
        # 2. Universal Quantity Calculation
        seed_qty = round(base_seed * area_acres, 1)
        
        # Iteratively calculate EVERY input defined in fert_map (No hardcoding Urea/DAP/Potash)
        input_quantities = {}
        input_costs = {}
        
        # Soil Multipliers (Legacy style, can be expanded for dynamic inputs later)
        soil_mults = self.soil_adjustments.get(soil_type, {})
        
        for input_name, base_rate in fert_map.items():
            # Apply soil multiplier if naming matches (e.g., urea_multiplier)
            mult_key = f"{input_name.lower()}_multiplier"
            mult = soil_mults.get(mult_key, 1.0)
            
            qty = round(base_rate * area_acres * mult, 1)
            if qty > 0:
                input_quantities[input_name] = qty
                # Determine cost
                price = self.input_costs['fertilizers'].get(input_name.lower().replace(' ', '_'), 25.0)
                if input_name == "Zinc Sulphate": price = 35.0
                input_costs[input_name] = round(qty * price, 2)

        # 3. Seed Cost
        cost_mult = variety_cfg.get('cost_multiplier', 1.0)
        seed_price = self.input_costs['seeds'].get(crop_type, 100) * cost_mult
        input_costs['Seeds'] = round(seed_qty * seed_price, 2)
        input_quantities['Seeds'] = seed_qty

        # 4. Protection (Herbicides/Pesticides)
        if is_high_fid:
            input_costs["Herbicides"] = round(area_acres * 1200.0, 2)
            input_costs["Pest Control"] = round(area_acres * 1500.0, 2)
        else:
            pest_rate = crop_data.get('base_input_config', {}).get('pesticide_liters_per_acre', 2.0)
            pest_qty = round(pest_rate * area_acres, 1)
            if pest_qty > 0:
                input_quantities["Pesticides"] = pest_qty
                input_costs["Pesticides"] = round(pest_qty * self.input_costs['pesticides']['per_liter'], 2)

        total_cost = sum(input_costs.values())

        # 5. Reasoning
        reasoning = [f"Crop Management: {crop_type} ({variety_name})."]
        if is_high_fid:
            reasoning.append(f"Seed Treatment: {detailed.get('seed_treatment')}.")
            for s in detailed.get('fertilizers', {}).get('top_dressing', []):
                reasoning.append(f"Top Dressing: Apply {s.get('Urea')}kg Urea per acre at {s.get('days')} days.")
        else:
            reasoning.append(f"Inputs optimized for {soil_type}.")

        return DemandCalculation(
            seed_quantity_kg=seed_qty,
            estimated_cost_inr=round(total_cost, 2),
            crop_type=crop_type,
            area_acres=area_acres,
            soil_type=soil_type,
            variety=variety_name,
            itemized_quantities=input_quantities,
            itemized_costs=input_costs,
            reasoning=reasoning,
            breakdown={"cost_per_acre": round(total_cost / area_acres, 2)},
            seed_treatment=detailed.get('seed_treatment') if is_high_fid else None,
            herbicides=detailed.get('herbicides') if is_high_fid else None,
            specific_pesticides=detailed.get('pest_control') if is_high_fid else None,
            fertilizer_splits=detailed.get('fertilizers') if is_high_fid else None,
            # Legacy fallbacks
            fertilizer_urea_kg=input_quantities.get('Urea', 0.0) if not is_high_fid else input_quantities.get('Urea', 0.0),
            fertilizer_dap_kg=input_quantities.get('DAP', 0.0),
            fertilizer_potash_kg=input_quantities.get('MOP', input_quantities.get('Potash', 0.0)),
            pesticide_requirement_liters=input_quantities.get('Pesticides', 0.0)
        )

    def bulk_calculate(self, demands: List[Dict]) -> Dict:
        """
        Aggregates requirements for an entire FPO.
        """
        totals = {
            'total_seed_kg': 0, 'total_urea_kg': 0, 'total_dap_kg': 0,
            'total_potash_kg': 0, 'total_pesticide_liters': 0, 'total_cost': 0
        }
        for d in demands:
            res = self.calculate(d['crop_type'], d['area_acres'], d.get('soil_type', 'Loamy Soil'))
            totals['total_seed_kg'] += res.seed_quantity_kg
            totals['total_urea_kg'] += res.fertilizer_urea_kg
            totals['total_dap_kg'] += res.fertilizer_dap_kg
            totals['total_potash_kg'] += res.fertilizer_potash_kg
            totals['total_pesticide_liters'] += res.pesticide_requirement_liters
            totals['total_cost'] += res.estimated_cost_inr

        return {k: round(v, 2) for k, v in totals.items()}