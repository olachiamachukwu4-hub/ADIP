import numpy as np
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class RiskAnalysisModel:
    """Supply chain risk analysis model."""
    
    def __init__(self):
        self.risk_weights = {
            'price_volatility': 0.25,
            'supply_tightness': 0.20,
            'macro_shock': 0.20,
            'weather_risk': 0.20,
            'trade_disruption': 0.15
        }
        
    def calculate_price_volatility_risk(self, prices: pd.Series, window: int = 30) -> float:
        """Calculate price volatility risk component (0-100)."""
        
        if len(prices) < window:
            return 50.0  # Default medium risk
        
        # Calculate rolling volatility
        returns = prices.pct_change().dropna()
        volatility = returns.rolling(window=window).std().iloc[-1]
        
        # Normalize to 0-100 scale
        # Assume volatility > 0.5 (50%) is maximum risk
        risk_score = min(volatility / 0.5 * 100, 100)
        
        return risk_score
    
    def calculate_supply_tightness_risk(self, supply_data: Dict) -> float:
        """Calculate supply tightness risk component (0-100)."""
        
        risk_factors = []
        
        # Import dependency
        if 'import_dependency' in supply_data:
            import_dep = supply_data['import_dependency']
            import_risk = min(import_dep * 100, 100)
            risk_factors.append(import_risk)
        
        # Inventory levels (if available)
        if 'inventory_ratio' in supply_data:
            inv_ratio = supply_data['inventory_ratio']
            # Low inventory = high risk
            inventory_risk = max(0, (1 - inv_ratio) * 100)
            risk_factors.append(inventory_risk)
        
        # Production capacity utilization
        if 'capacity_utilization' in supply_data:
            capacity = supply_data['capacity_utilization']
            # High utilization = higher risk
            capacity_risk = capacity * 100
            risk_factors.append(capacity_risk)
        
        if not risk_factors:
            return 50.0  # Default medium risk
        
        return np.mean(risk_factors)
    
    def calculate_macro_shock_risk(self, macro_data: Dict) -> float:
        """Calculate macroeconomic shock risk component (0-100)."""
        
        risk_factors = []
        
        # Exchange rate volatility
        if 'fx_volatility' in macro_data:
            fx_vol = macro_data['fx_volatility']
            fx_risk = min(fx_vol * 200, 100)  # Scale appropriately
            risk_factors.append(fx_risk)
        
        # Inflation rate
        if 'inflation_rate' in macro_data:
            inflation = macro_data['inflation_rate']
            # High inflation = higher risk
            inflation_risk = min(abs(inflation) * 10, 100)
            risk_factors.append(inflation_risk)
        
        # GDP growth (negative growth = higher risk)
        if 'gdp_growth' in macro_data:
            gdp_growth = macro_data['gdp_growth']
            gdp_risk = max(0, (-gdp_growth + 2) * 25)  # Normalize around 2% growth
            risk_factors.append(gdp_risk)
        
        # Political stability index
        if 'political_stability' in macro_data:
            stability = macro_data['political_stability']  # Assume 0-10 scale
            political_risk = (10 - stability) * 10
            risk_factors.append(political_risk)
        
        if not risk_factors:
            return 30.0  # Default low-medium risk
        
        return np.mean(risk_factors)
    
    def calculate_weather_risk(self, weather_data: Dict, region: str) -> float:
        """Calculate weather and climate risk component (0-100)."""
        
        risk_factors = []
        
        # Rainfall anomaly
        if 'rainfall_anomaly' in weather_data:
            rainfall_anom = weather_data['rainfall_anomaly']
            # Both drought and excess rain are risky
            rainfall_risk = min(abs(rainfall_anom) * 50, 100)
            risk_factors.append(rainfall_risk)
        
        # Temperature anomaly
        if 'temperature_anomaly' in weather_data:
            temp_anom = weather_data['temperature_anomaly']
            temp_risk = min(abs(temp_anom) * 25, 100)
            risk_factors.append(temp_risk)
        
        # Extreme weather events
        if 'extreme_weather_count' in weather_data:
            extreme_count = weather_data['extreme_weather_count']
            extreme_risk = min(extreme_count * 20, 100)
            risk_factors.append(extreme_risk)
        
        # Climate zone specific risks
        climate_risk = self._get_climate_zone_risk(region)
        risk_factors.append(climate_risk)
        
        if not risk_factors:
            return 25.0  # Default low risk
        
        return np.mean(risk_factors)
    
    def calculate_trade_disruption_risk(self, trade_data: Dict) -> float:
        """Calculate trade disruption risk component (0-100)."""
        
        risk_factors = []
        
        # Port congestion
        if 'port_congestion_index' in trade_data:
            congestion = trade_data['port_congestion_index']
            risk_factors.append(congestion)
        
        # Trade route disruptions
        if 'route_disruptions' in trade_data:
            disruptions = trade_data['route_disruptions']
            disruption_risk = min(disruptions * 25, 100)
            risk_factors.append(disruption_risk)
        
        # Trade policy changes
        if 'trade_policy_risk' in trade_data:
            policy_risk = trade_data['trade_policy_risk']
            risk_factors.append(policy_risk)
        
        # Transportation costs
        if 'transport_cost_increase' in trade_data:
            cost_increase = trade_data['transport_cost_increase']
            cost_risk = min(cost_increase * 100, 100)
            risk_factors.append(cost_risk)
        
        if not risk_factors:
            return 20.0  # Default low risk
        
        return np.mean(risk_factors)
    
    def _get_climate_zone_risk(self, region: str) -> float:
        """Get baseline climate risk by region."""
        
        # Simplified climate risk mapping
        climate_risks = {
            'sahel': 80,      # High drought risk
            'tropical': 60,   # Cyclone/hurricane risk
            'arid': 70,       # Water scarcity
            'temperate': 30,  # Moderate risk
            'mediterranean': 50,  # Drought/fire risk
            'continental': 40,    # Extreme temperatures
        }
        
        # Try to match region to climate zone (simplified)
        region_lower = region.lower()
        for climate_zone, risk in climate_risks.items():
            if climate_zone in region_lower:
                return risk
        
        return 40.0  # Default moderate risk
    
    def calculate_composite_risk_index(self, commodity_id: str, region: str,
                                     price_data: pd.Series, supply_data: Dict,
                                     macro_data: Dict, weather_data: Dict,
                                     trade_data: Dict) -> Dict:
        """Calculate composite supply chain risk index."""
        
        # Calculate individual risk components
        price_vol_risk = self.calculate_price_volatility_risk(price_data)
        supply_risk = self.calculate_supply_tightness_risk(supply_data)
        macro_risk = self.calculate_macro_shock_risk(macro_data)
        weather_risk = self.calculate_weather_risk(weather_data, region)
        trade_risk = self.calculate_trade_disruption_risk(trade_data)
        
        # Calculate weighted composite score
        composite_score = (
            self.risk_weights['price_volatility'] * price_vol_risk +
            self.risk_weights['supply_tightness'] * supply_risk +
            self.risk_weights['macro_shock'] * macro_risk +
            self.risk_weights['weather_risk'] * weather_risk +
            self.risk_weights['trade_disruption'] * trade_risk
        )
        
        # Determine risk level
        if composite_score >= 80:
            risk_level = "critical"
        elif composite_score >= 60:
            risk_level = "high"
        elif composite_score >= 40:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Generate alerts
        alerts = self._generate_risk_alerts(
            price_vol_risk, supply_risk, macro_risk, weather_risk, trade_risk
        )
        
        # Driver breakdown
        drivers = {
            'price_volatility': {
                'score': price_vol_risk,
                'weight': self.risk_weights['price_volatility'],
                'contribution': self.risk_weights['price_volatility'] * price_vol_risk
            },
            'supply_tightness': {
                'score': supply_risk,
                'weight': self.risk_weights['supply_tightness'],
                'contribution': self.risk_weights['supply_tightness'] * supply_risk
            },
            'macro_shock': {
                'score': macro_risk,
                'weight': self.risk_weights['macro_shock'],
                'contribution': self.risk_weights['macro_shock'] * macro_risk
            },
            'weather_risk': {
                'score': weather_risk,
                'weight': self.risk_weights['weather_risk'],
                'contribution': self.risk_weights['weather_risk'] * weather_risk
            },
            'trade_disruption': {
                'score': trade_risk,
                'weight': self.risk_weights['trade_disruption'],
                'contribution': self.risk_weights['trade_disruption'] * trade_risk
            }
        }
        
        return {
            'commodity_id': commodity_id,
            'region': region,
            'risk_index': round(composite_score, 2),
            'risk_level': risk_level,
            'component_scores': {
                'price_volatility_score': round(price_vol_risk, 2),
                'supply_tightness_score': round(supply_risk, 2),
                'macro_shock_score': round(macro_risk, 2),
                'weather_risk_score': round(weather_risk, 2),
                'trade_disruption_score': round(trade_risk, 2)
            },
            'drivers': drivers,
            'alerts': alerts,
            'assessment_date': datetime.utcnow().date(),
            'confidence': self._calculate_confidence(supply_data, macro_data, weather_data, trade_data)
        }
    
    def _generate_risk_alerts(self, price_vol: float, supply: float, macro: float,
                            weather: float, trade: float) -> List[Dict]:
        """Generate risk alerts based on component scores."""
        
        alerts = []
        
        if price_vol > 70:
            alerts.append({
                'type': 'price_volatility',
                'severity': 'high',
                'message': 'Extremely high price volatility detected',
                'recommendation': 'Consider hedging strategies or diversifying suppliers'
            })
        
        if supply > 80:
            alerts.append({
                'type': 'supply_shortage',
                'severity': 'critical',
                'message': 'Critical supply tightness indicators',
                'recommendation': 'Secure alternative supply sources immediately'
            })
        
        if macro > 75:
            alerts.append({
                'type': 'macro_instability',
                'severity': 'high',
                'message': 'Macroeconomic instability detected',
                'recommendation': 'Monitor currency fluctuations and policy changes'
            })
        
        if weather > 70:
            alerts.append({
                'type': 'weather_risk',
                'severity': 'high',
                'message': 'Severe weather conditions affecting supply regions',
                'recommendation': 'Prepare for potential supply disruptions'
            })
        
        if trade > 65:
            alerts.append({
                'type': 'trade_disruption',
                'severity': 'medium',
                'message': 'Trade route or policy disruptions detected',
                'recommendation': 'Evaluate alternative trade routes'
            })
        
        return alerts
    
    def _calculate_confidence(self, supply_data: Dict, macro_data: Dict,
                            weather_data: Dict, trade_data: Dict) -> float:
        """Calculate confidence level in risk assessment (0-1)."""
        
        data_completeness = []
        
        # Check data availability for each component
        data_completeness.append(len(supply_data) / 4)  # Expected 4 supply indicators
        data_completeness.append(len(macro_data) / 4)   # Expected 4 macro indicators
        data_completeness.append(len(weather_data) / 3) # Expected 3 weather indicators
        data_completeness.append(len(trade_data) / 4)   # Expected 4 trade indicators
        
        # Average data completeness
        avg_completeness = min(np.mean(data_completeness), 1.0)
        
        return round(avg_completeness, 2)


class SupplyChainRiskService:
    """Service for managing supply chain risk analysis."""
    
    def __init__(self):
        self.risk_model = RiskAnalysisModel()
        self.risk_cache = {}
    
    def assess_commodity_risk(self, commodity_id: str, region: str,
                            price_df: pd.DataFrame, external_data: Dict) -> Dict:
        """Assess risk for a specific commodity in a region."""
        
        try:
            # Extract price series
            price_series = price_df['price_usd'] if 'price_usd' in price_df.columns else price_df['price']
            
            # Extract external data components
            supply_data = external_data.get('supply', {})
            macro_data = external_data.get('macro', {})
            weather_data = external_data.get('weather', {})
            trade_data = external_data.get('trade', {})
            
            # Calculate risk
            risk_assessment = self.risk_model.calculate_composite_risk_index(
                commodity_id=commodity_id,
                region=region,
                price_data=price_series,
                supply_data=supply_data,
                macro_data=macro_data,
                weather_data=weather_data,
                trade_data=trade_data
            )
            
            # Cache result
            cache_key = f"{commodity_id}_{region}_{datetime.utcnow().date()}"
            self.risk_cache[cache_key] = risk_assessment
            
            return {
                'status': 'success',
                'risk_assessment': risk_assessment
            }
            
        except Exception as e:
            logger.error(f"Error assessing risk for {commodity_id} in {region}: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def batch_risk_assessment(self, assessments: List[Dict]) -> Dict:
        """Perform batch risk assessments."""
        
        results = {}
        successful = 0
        failed = 0
        
        for assessment in assessments:
            commodity_id = assessment['commodity_id']
            region = assessment['region']
            price_df = assessment['price_data']
            external_data = assessment['external_data']
            
            result = self.assess_commodity_risk(commodity_id, region, price_df, external_data)
            
            key = f"{commodity_id}_{region}"
            results[key] = result
            
            if result['status'] == 'success':
                successful += 1
            else:
                failed += 1
        
        return {
            'batch_results': results,
            'summary': {
                'total_assessments': len(assessments),
                'successful': successful,
                'failed': failed,
                'success_rate': successful / len(assessments) * 100
            }
        }
    
    def get_risk_trends(self, commodity_id: str, region: str,
                       days: int = 30) -> Dict:
        """Get risk trend analysis for a commodity-region pair."""
        
        # This would typically query historical risk assessments from database
        # For now, return placeholder structure
        
        return {
            'commodity_id': commodity_id,
            'region': region,
            'trend_period_days': days,
            'risk_trend': 'stable',  # stable, increasing, decreasing
            'avg_risk_index': 45.5,
            'risk_volatility': 8.2,
            'trend_direction': 0.05,  # Small increase
            'alert_frequency': 2  # Number of alerts in period
        }