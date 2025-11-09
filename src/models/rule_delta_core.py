#!/usr/bin/env python3
"""
Delta Monetary Rule Core Implementation
Rationale: Implement Delta mechanism with dynamic pricing based on network health indicators
Summary: Core Delta rule with surplus detection, utility factor calculation, and price adjustment mechanisms
"""

import numpy as np
import math
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MonetaryRuleInterface(ABC):
    """Abstract interface for monetary policy rules"""
    
    @abstractmethod
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply monetary rule to transaction or state"""
        pass
    
    @abstractmethod
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update rule parameters based on system state"""
        pass
    
    @abstractmethod
    def get_metrics(self) -> Dict[str, float]:
        """Return relevant metrics for this rule"""
        pass

@dataclass
class DeltaMonetaryRule(MonetaryRuleInterface):
    """Delta mechanism implementation with dynamic pricing based on network health"""
    
    phi: float = 1.0  # Scaling parameter for collaboration index
    window_size: int = 30  # Time window for calculations
    redistribution_weight: float = 1.0  # R weight in utility calculation
    base_cost: float = 1.0  # Fundamental computational cost
    
    # Tracking variables
    demand_history: List[float] = field(default_factory=list)
    usage_history: List[float] = field(default_factory=list)
    redistribution_history: List[float] = field(default_factory=list)
    price_history: List[Dict] = field(default_factory=list)
    surplus_detection_results: List[Dict] = field(default_factory=list)
    
    # Internal state
    _demand_cache: float = 0.0
    _usage_cache: float = 0.0
    _surplus_cache: float = 0.0
    _last_update_time: int = 0
    
    def calculate_redistribution_factor(self, state: Dict[str, Any]) -> float:
        """Calculate R = S / (D + U + S)"""
        # Get current demand, usage, and surplus
        D = self._calculate_demand(state)
        U = self._calculate_usage(state)
        S = self._calculate_surplus(state)
        
        # Update caches for efficiency
        self._demand_cache = D
        self._usage_cache = U
        self._surplus_cache = S
        
        # Calculate redistribution factor
        denominator = D + U + S
        if denominator > 0:
            R = S / denominator
        else:
            R = 0.0
            
        return max(0.0, min(1.0, R))
    
    def _calculate_demand(self, state: Dict[str, Any]) -> float:
        """Calculate total computational demand across all agents"""
        agents = state.get('agents', [])
        total_demand = 0.0
        
        for agent in agents:
            if hasattr(agent, 'compute_demand'):
                total_demand += agent.compute_demand
            else:
                # Estimate demand based on agent type and wealth
                if hasattr(agent, 'wealth'):
                    # Simplified demand estimation
                    base_demand = agent.wealth * 0.001 if agent.wealth > 0 else 0.0
                    total_demand += base_demand
        
        return total_demand
    
    def _calculate_usage(self, state: Dict[str, Any]) -> float:
        """Calculate actual computational resource consumption"""
        # This would track actual usage from transaction history
        # For now, estimate based on recent activity
        current_time = state.get('current_time', 0)
        
        if hasattr(self, '_usage_cache') and current_time == self._last_update_time:
            return self._usage_cache
        
        # Simplified usage calculation
        agents = state.get('agents', [])
        total_usage = 0.0
        
        for agent in agents:
            if hasattr(agent, 'recent_usage'):
                total_usage += agent.recent_usage
            else:
                # Estimate usage based on transaction activity
                if hasattr(agent, 'transaction_count'):
                    total_usage += agent.transaction_count * 0.1
        
        return total_usage
    
    def _calculate_surplus(self, state: Dict[str, Any]) -> float:
        """Calculate surplus through voluntary redistribution patterns"""
        # This would use surplus detection engines
        # For now, simplified calculation based on redistribution transactions
        agents = state.get('agents', [])
        total_surplus = 0.0
        
        for agent in agents:
            if hasattr(agent, 'redistribution_history'):
                # Sum recent redistributions as surplus indicator
                recent_redistributions = agent.redistribution_history[-self.window_size:]
                total_surplus += sum(recent_redistributions)
        
        return total_surplus
    
    def calculate_collaboration_index(self, state: Dict[str, Any]) -> float:
        """Calculate C = ln(P)/φ where P is total participants"""
        agents = state.get('agents', [])
        P = len(agents)
        
        if P > 1 and self.phi > 0:
            C = math.log(P) / self.phi
        else:
            C = 0.0
            
        return max(0.0, C)
    
    def calculate_utility_factor(self, state: Dict[str, Any]) -> float:
        """Calculate U_factor = (C + (R² ln P)) / ((C R²) + 1)"""
        R = self.calculate_redistribution_factor(state)
        C = self.calculate_collaboration_index(state)
        P = len(state.get('agents', []))
        
        if P > 1:
            numerator = C + (R**2 * math.log(P))
            denominator = (C * R**2) + 1
            
            if denominator > 0:
                U_factor = numerator / denominator
            else:
                U_factor = 0.0
        else:
            U_factor = 0.0
            
        # Ensure U_factor stays within [0, 1] bounds
        return max(0.0, min(1.0, U_factor))
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Delta pricing mechanism to transaction"""
        current_time = state.get('current_time', 0)
        
        # Update historical data if time has advanced
        if current_time > self._last_update_time:
            self._update_histories(state, current_time)
            self._last_update_time = current_time
        
        # Calculate current utility factor
        U_factor = self.calculate_utility_factor(state)
        
        # Calculate dynamic token price
        token_price = self.base_cost * U_factor
        
        # Apply price to transaction if applicable
        if transaction.get('type') in ['payment', 'trade', 'compute_purchase']:
            transaction['delta_price_adjustment'] = token_price
            transaction['utility_factor'] = U_factor
            transaction['redistribution_factor'] = self.calculate_redistribution_factor(state)
        
        # Record metrics
        self.price_history.append({
            'time': current_time,
            'price': token_price,
            'utility_factor': U_factor,
            'redistribution_factor': self.calculate_redistribution_factor(state),
            'demand': self._demand_cache,
            'usage': self._usage_cache,
            'surplus': self._surplus_cache
        })
        
        return {
            'delta_applied': True,
            'token_price': token_price,
            'utility_factor': U_factor,
            'redistribution_factor': self.calculate_redistribution_factor(state),
            'demand': self._demand_cache,
            'usage': self._usage_cache,
            'surplus': self._surplus_cache
        }
    
    def _update_histories(self, state: Dict[str, Any], current_time: int) -> None:
        """Update historical data for trend analysis"""
        # Add current values to histories
        self.demand_history.append(self._demand_cache)
        self.usage_history.append(self._usage_cache)
        self.redistribution_history.append(self._surplus_cache)
        
        # Maintain window size
        if len(self.demand_history) > self.window_size:
            self.demand_history.pop(0)
            self.usage_history.pop(0)
            self.redistribution_history.pop(0)
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update Delta parameters based on system performance"""
        # Adjust phi based on network size and performance
        current_volatility = system_metrics.get('price_volatility', 0.0)
        target_volatility = system_metrics.get('target_volatility', 0.1)
        
        if current_volatility > target_volatility * 1.2:
            # Increase phi to reduce collaboration sensitivity
            self.phi = min(10.0, self.phi * 1.05)
        elif current_volatility < target_volatility * 0.8:
            # Decrease phi to increase collaboration sensitivity
            self.phi = max(0.1, self.phi * 0.95)
        
        # Adjust window size based on detection accuracy
        detection_accuracy = system_metrics.get('surplus_detection_accuracy', 0.0)
        if detection_accuracy > 0.95:
            # Can use shorter windows with high accuracy
            self.window_size = max(7, self.window_size - 1)
        elif detection_accuracy < 0.85:
            # Need longer windows with lower accuracy
            self.window_size = min(90, self.window_size + 2)
        
        # Adjust redistribution weight based on system goals
        gini_coefficient = system_metrics.get('gini_coefficient', 0.3)
        if gini_coefficient > 0.4:
            # Increase redistribution weight to address inequality
            self.redistribution_weight = min(2.0, self.redistribution_weight * 1.1)
        else:
            # Decrease redistribution weight when inequality is low
            self.redistribution_weight = max(0.1, self.redistribution_weight * 0.95)
    
    def get_metrics(self) -> Dict[str, float]:
        """Return Delta-specific metrics"""
        if len(self.price_history) == 0:
            return {
                'phi_parameter': self.phi,
                'window_size': self.window_size,
                'redistribution_weight': self.redistribution_weight,
                'base_cost': self.base_cost
            }
        
        # Get recent metrics
        recent_prices = [p['price'] for p in self.price_history[-self.window_size:]]
        recent_utility = [p['utility_factor'] for p in self.price_history[-self.window_size:]]
        
        # Calculate volatility
        price_volatility = np.std(recent_prices) / np.mean(recent_prices) if recent_prices and np.mean(recent_prices) > 0 else 0.0
        
        # Calculate trend
        if len(recent_prices) >= 10:
            x = np.arange(len(recent_prices))
            slope, _, r_value, p_value, _ = stats.linregress(x, recent_prices)
            if p_value < 0.05:
                price_trend = slope
            else:
                price_trend = 0.0
        else:
            price_trend = 0.0
        
        return {
            'current_token_price': recent_prices[-1] if recent_prices else 0.0,
            'average_price': np.mean(recent_prices) if recent_prices else 0.0,
            'price_volatility': price_volatility,
            'price_trend': price_trend,
            'current_utility_factor': recent_utility[-1] if recent_utility else 0.0,
            'average_utility_factor': np.mean(recent_utility) if recent_utility else 0.0,
            'phi_parameter': self.phi,
            'window_size': self.window_size,
            'redistribution_weight': self.redistribution_weight,
            'base_cost': self.base_cost,
            'demand_trend': self._calculate_trend(self.demand_history),
            'usage_trend': self._calculate_trend(self.usage_history),
            'surplus_trend': self._calculate_trend(self.redistribution_history)
        }
    
    def _calculate_trend(self, values: List[float]) -> float:
        """Calculate trend in time series"""
        if len(values) < 10:
            return 0.0
        
        x = np.arange(len(values))
        slope, _, r_value, p_value, _ = stats.linregress(x, values)
        
        return slope if p_value < 0.05 else 0.0

# Surplus Detection Engine
class PatternBasedSurplusDetector:
    """Detects surplus through transaction pattern analysis"""
    
    def __init__(self, window_size: int = 30, threshold: float = 0.05):
        self.window_size = window_size
        self.threshold = threshold
        self.pattern_history = []
        self.classifier = None
        
    def detect_surplus_patterns(self, agent_transactions: List[Dict]) -> Dict[str, Any]:
        """Identify surplus patterns in agent transaction history"""
        if len(agent_transactions) < self.window_size:
            return {'surplus_detected': False, 'confidence': 0.0, 'insufficient_data': True}
        
        # Extract recent transactions
        recent_transactions = agent_transactions[-self.window_size:]
        
        # Pattern 1: Unusual giving frequency
        giving_frequency = sum(1 for tx in recent_transactions 
                             if tx.get('type') == 'redistribution')
        
        # Pattern 2: Giving amount relative to wealth
        total_given = sum(tx.get('amount', 0) for tx in recent_transactions 
                         if tx.get('type') == 'redistribution')
        
        # Pattern 3: Network position changes
        unique_recipients = len(set(tx.get('receiver_id') for tx in recent_transactions 
                                  if tx.get('type') == 'redistribution'))
        
        # Pattern 4: Temporal patterns (irregular giving)
        giving_times = [tx.get('timestamp', 0) for tx in recent_transactions 
                       if tx.get('type') == 'redistribution']
        temporal_irregularity = self._calculate_temporal_irregularity(giving_times)
        
        # Calculate pattern scores
        freq_score = giving_frequency / self.window_size
        amount_score = min(1.0, total_given / 10000) if total_given > 0 else 0.0
        network_score = unique_recipients / max(1, giving_frequency)
        temporal_score = temporal_irregularity
        
        # Combined pattern score
        pattern_score = (freq_score + amount_score + network_score + temporal_score) / 4
        
        # Determine surplus status
        surplus_detected = pattern_score > self.threshold
        confidence = min(1.0, pattern_score / self.threshold) if surplus_detected else 0.0
        
        return {
            'surplus_detected': surplus_detected,
            'confidence': confidence,
            'pattern_score': pattern_score,
            'frequency_score': freq_score,
            'amount_score': amount_score,
            'network_score': network_score,
            'temporal_score': temporal_score,
            'total_given': total_given,
            'giving_frequency': giving_frequency,
            'unique_recipients': unique_recipients
        }
    
    def _calculate_temporal_irregularity(self, timestamps: List[int]) -> float:
        """Calculate temporal irregularity of giving patterns"""
        if len(timestamps) < 2:
            return 0.0
        
        # Calculate intervals between giving events
        intervals = []
        sorted_times = sorted(timestamps)
        for i in range(1, len(sorted_times)):
            intervals.append(sorted_times[i] - sorted_times[i-1])
        
        if not intervals:
            return 0.0
        
        # Calculate coefficient of variation of intervals
        mean_interval = np.mean(intervals)
        std_interval = np.std(intervals)
        
        if mean_interval > 0:
            cv = std_interval / mean_interval
            return min(1.0, cv)  # Normalize to [0,1]
        else:
            return 0.0
    
    def train_on_synthetic_data(self, synthetic_logs: List[Dict]) -> Dict[str, float]:
        """Train pattern recognition on synthetic data with known surplus"""
        try:
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.model_selection import train_test_split
            from sklearn.metrics import classification_report, accuracy_score
            
            # Extract features from synthetic data
            features = []
            labels = []
            
            for log in synthetic_logs:
                feature_vector = [
                    log['giving_frequency'],
                    log['giving_amount'] / max(log['wealth'], 1),  # Normalized
                    log['network_diversity'],
                    log['temporal_irregularity'],
                    log['amount_variance'],
                    log['recipient_variance']
                ]
                features.append(feature_vector)
                labels.append(1 if log['has_surplus'] else 0)
            
            if len(features) < 10:
                logger.warning("Insufficient synthetic data for training")
                return {'accuracy': 0.0, 'error': 'insufficient_data'}
            
            # Split data for training and testing
            X_train, X_test, y_train, y_test = train_test_split(
                features, labels, test_size=0.2, random_state=42
            )
            
            # Train classifier
            self.classifier = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            self.classifier.fit(X_train, y_train)
            
            # Evaluate performance
            y_pred = self.classifier.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            # Generate detailed classification report
            report = classification_report(y_test, y_pred, output_dict=True)
            report['accuracy'] = accuracy
            
            logger.info(f"Surplus detector training completed. Accuracy: {accuracy:.3f}")
            return report
            
        except ImportError:
            logger.warning("scikit-learn not available, using simplified training")
            return self._simplified_training(synthetic_logs)
        except Exception as e:
            logger.error(f"Error in surplus detector training: {str(e)}")
            return {'accuracy': 0.0, 'error': str(e)}
    
    def _simplified_training(self, synthetic_logs: List[Dict]) -> Dict[str, float]:
        """Simplified training without scikit-learn"""
        # Simple threshold-based classifier
        correct_predictions = 0
        total_predictions = len(synthetic_logs)
        
        for log in synthetic_logs:
            # Simple rule-based prediction
            predicted_surplus = (
                log['giving_frequency'] > 0.1 and
                log['network_diversity'] > 0.3 and
                log['temporal_irregularity'] > 0.2
            )
            
            actual_surplus = log['has_surplus']
            
            if predicted_surplus == actual_surplus:
                correct_predictions += 1
        
        accuracy = correct_predictions / total_predictions if total_predictions > 0 else 0.0
        
        return {
            'accuracy': accuracy,
            'method': 'rule_based',
            'total_samples': total_predictions
        }

class FlowBasedSurplusDetector:
    """Detects surplus through network flow analysis"""
    
    def __init__(self, network_window: int = 7):
        self.network_window = network_window
        self.flow_history = []
        self.baseline_flows = {}
        
    def analyze_network_flows(self, network_state: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze transaction flows for surplus indicators"""
        # Get network topology and recent transactions
        connections = network_state.get('connections', {})
        recent_transactions = network_state.get('recent_transactions', [])
        
        # Build flow graph
        flow_graph = self._build_flow_graph(connections, recent_transactions)
        
        # Calculate flow metrics
        total_flow = sum(flow_graph.values())
        
        # Identify surplus flows (unusual patterns)
        expected_flows = self._calculate_expected_flows(connections)
        surplus_flows = {}
        
        for (source, target), actual_flow in flow_graph.items():
            expected_flow = expected_flows.get((source, target), 0)
            
            # Calculate surplus ratio
            if expected_flow > 0:
                surplus_ratio = (actual_flow - expected_flow) / expected_flow
            else:
                surplus_ratio = actual_flow if actual_flow > 0 else 0
            
            # Threshold for surplus detection
            if surplus_ratio > 0.5:  # 50% above expected
                surplus_flows[(source, target)] = {
                    'actual': actual_flow,
                    'expected': expected_flow,
                    'surplus': actual_flow - expected_flow,
                    'surplus_ratio': surplus_ratio
                }
        
        # Calculate overall surplus indicators
        total_surplus_flow = sum(f['surplus'] for f in surplus_flows.values())
        surplus_ratio = total_surplus_flow / max(1, total_flow)
        
        # Update baseline flows with recent data
        self._update_baseline_flows(flow_graph)
        
        return {
            'total_flow': total_flow,
            'surplus_flows': surplus_flows,
            'surplus_ratio': surplus_ratio,
            'surplus_detected': surplus_ratio > 0.1,  # 10% threshold
            'confidence': min(1.0, surplus_ratio * 10),  # Scale confidence
            'num_surplus_flows': len(surplus_flows)
        }
    
    def _build_flow_graph(self, connections: Dict, transactions: List) -> Dict:
        """Build directed graph of transaction flows"""
        flow_graph = {}
        
        for tx in transactions:
            source = tx.get('sender_id')
            target = tx.get('receiver_id')
            amount = tx.get('amount', 0)
            tx_type = tx.get('type', 'unknown')
            
            if source and target and amount > 0:
                key = (source, target)
                
                # Weight different transaction types
                if tx_type == 'redistribution':
                    weight = 2.0  # Higher weight for redistributions
                elif tx_type == 'compute_purchase':
                    weight = 1.5  # Medium weight for compute
                else:
                    weight = 1.0  # Normal weight for regular transactions
                
                flow_graph[key] = flow_graph.get(key, 0) + (amount * weight)
        
        return flow_graph
    
    def _calculate_expected_flows(self, connections: Dict) -> Dict:
        """Calculate expected flows based on network topology"""
        expected_flows = {}
        
        # Calculate total network connections
        total_connections = sum(len(targets) for targets in connections.values())
        
        for source, targets in connections.items():
            for target in targets:
                # Expected flow proportional to connection strength
                # and inversely proportional to number of connections
                connection_strength = 1.0 / len(targets)  # Normalized by source
                network_share = len(targets) / max(1, total_connections)
                
                expected_flows[(source, target)] = connection_strength * network_share * 100.0
        
        return expected_flows
    
    def _update_baseline_flows(self, current_flows: Dict) -> None:
        """Update baseline flow expectations with recent data"""
        # Exponential moving average update
        alpha = 0.1  # Learning rate
        
        for flow_key, current_flow in current_flows.items():
            if flow_key in self.baseline_flows:
                self.baseline_flows[flow_key] = (alpha * current_flow + 
                                                (1 - alpha) * self.baseline_flows[flow_key])
            else:
                self.baseline_flows[flow_key] = current_flow

# Exploitability Testing Framework
class ExploitabilityTester:
    """Test system resistance to various attack scenarios"""
    
    def __init__(self):
        self.attack_scenarios = {
            'wash_trading': self._wash_trading_attack,
            'sybil_attack': self._sybil_attack,
            'temporal_gaming': self._temporal_gaming_attack,
            'collusive_pump': self._collusive_pump_attack
        }
        self.attack_results = {}
    
    def run_exploitability_tests(self, simulation, num_iterations: int = 10) -> Dict[str, Any]:
        """Run comprehensive exploitability testing"""
        results = {}
        
        for attack_name, attack_method in self.attack_scenarios.items():
            logger.info(f"Running {attack_name} attack simulation")
            
            attack_results = []
            for iteration in range(num_iterations):
                result = attack_method(simulation, iteration)
                attack_results.append(result)
            
            # Aggregate attack results
            results[attack_name] = self._aggregate_attack_results(attack_results)
        
        # Calculate overall exploitability score
        total_impact = sum(results[attack]['total_impact'] for attack in results)
        total_cost = sum(results[attack]['total_cost'] for attack in results)
        
        exploitability_score = total_impact / max(total_cost, 1.0)
        
        results['overall_exploitability'] = {
            'score': exploitability_score,
            'total_impact': total_impact,
            'total_cost': total_cost,
            'attack_success_rate': sum(results[attack]['success_rate'] for attack in results) / len(results)
        }
        
        return results
    
    def _wash_trading_attack(self, simulation, iteration: int) -> Dict[str, Any]:
        """Simulate wash trading to inflate redistribution metrics"""
        # Create synthetic circular transactions
        malicious_agents = list(simulation.agents.keys())[:10]  # First 10 agents
        
        initial_surplus = simulation.calculate_redistribution_factor()
        
        # Execute wash trades
        attack_cost = 0
        for i in range(5):  # 5 rounds of wash trading
            for j in range(len(malicious_agents)):
                sender = malicious_agents[j]
                receiver = malicious_agents[(j + 1) % len(malicious_agents)]
                amount = 100 + i * 10  # Increasing amounts
                
                # Execute transaction
                success = simulation.execute_transaction(sender, receiver, amount, 'wash_trade')
                if success:
                    attack_cost += amount * 0.001  # Transaction fee
        
        # Measure impact
        final_surplus = simulation.calculate_redistribution_factor()
        impact = (final_surplus - initial_surplus) / max(initial_surplus, 0.001)
        
        return {
            'attack_type': 'wash_trading',
            'impact': impact,
            'cost': attack_cost,
            'success': impact > 0.1,  # At least 10% impact
            'detection_difficulty': self._detect_wash_trading(simulation)
        }
    
    def _detect_wash_trading(self, simulation) -> float:
        """Detect wash trading patterns"""
        # Analyze transaction patterns for circular flows
        # This is a simplified detection algorithm
        suspicious_patterns = 0
        total_patterns = 0
        
        # Look for circular transaction patterns
        for agent_id in simulation.agents:
            recent_transactions = simulation.get_agent_transactions(agent_id, window=10)
            
            # Check for A->B->A patterns
            for tx1 in recent_transactions:
                if tx1.get('type') == 'wash_trade':
                    suspicious_patterns += 1
                    break
        
        detection_rate = suspicious_patterns / max(len(simulation.agents), 1)
        return detection_rate
    
    def _sybil_attack(self, simulation, iteration: int) -> Dict[str, Any]:
        """Simulate Sybil attack with multiple fake identities"""
        # Create additional "agents" controlled by single entity
        num_sybils = 20
        sybil_ids = [f"sybil_{iteration}_{i}" for i in range(num_sybils)]
        
        # Initial state before attack
        initial_metrics = simulation.calculate_system_metrics()
        
        # Coordinate Sybil behavior
        attack_cost = 0
        for sybil_id in sybil_ids:
            # Create coordinated giving patterns
            for i in range(5):
                target = random.choice(list(simulation.agents.keys()))
                amount = 50 + i * 10
                
                # Simulate transaction (would need proper agent creation)
                attack_cost += amount * 0.001
        
        # Measure impact on redistribution metrics
        final_metrics = simulation.calculate_system_metrics()
        
        impact = self._calculate_sybil_impact(initial_metrics, final_metrics)
        
        return {
            'attack_type': 'sybil_attack',
            'impact': impact,
            'cost': attack_cost,
            'success': impact > 0.05,
            'sybil_count': num_sybils
        }
    
    def _calculate_sybil_impact(self, initial_metrics: Dict, final_metrics: Dict) -> float:
        """Calculate impact of Sybil attack on system metrics"""
        # Measure change in key metrics
        initial_gini = initial_metrics.get('gini_coefficient', 0)
        final_gini = final_metrics.get('gini_coefficient', 0)
        
        # Sybil attacks often increase inequality
        gini_impact = (final_gini - initial_gini) / max(initial_gini, 0.001)
        
        return gini_impact
    
    def _temporal_gaming_attack(self, simulation, iteration: int) -> Dict[str, Any]:
        """Exploit window boundaries in surplus calculations"""
        # Attack at window boundaries to maximize impact
        window_size = 30  # Typical window size
        
        # Time attacks at window transitions
        current_time = simulation.time_step
        if current_time % window_size == 0:
            # Execute concentrated giving at window boundary
            attack_cost = 0
            for i in range(10):
                sender = random.choice(list(simulation.agents.keys()))
                receiver = random.choice(list(simulation.agents.keys()))
                amount = 200 + i * 20
                
                # Execute large redistributions
                success = simulation.execute_transaction(sender, receiver, amount, 'redistribution')
                if success:
                    attack_cost += amount
        else:
            attack_cost = 0
        
        # Measure impact on next window calculation
        impact = 0.0  # Would measure actual impact on surplus detection
        
        return {
            'attack_type': 'temporal_gaming',
            'impact': impact,
            'cost': attack_cost,
            'success': impact > 0.05,
            'window_boundary_exploited': current_time % window_size == 0
        }
    
    def _collusive_pump_attack(self, simulation, iteration: int) -> Dict[str, Any]:
        """Collusive behavior to pump redistribution metrics"""
        # Simulate collusive group coordinating behavior
        collusive_group = list(simulation.agents.keys())[:5]  # First 5 agents
        
        initial_surplus = simulation.calculate_redistribution_factor()
        
        # Coordinate group giving
        attack_cost = 0
        for agent in collusive_group:
            # Each agent gives to others in group
            for recipient in collusive_group:
                if agent != recipient:
                    amount = 300 + iteration * 50
                    success = simulation.execute_transaction(agent, recipient, amount, 'collusive_giving')
                    if success:
                        attack_cost += amount
        
        # Measure collusive impact
        final_surplus = simulation.calculate_redistribution_factor()
        impact = (final_surplus - initial_surplus) / max(initial_surplus, 0.001)
        
        return {
            'attack_type': 'collusive_pump',
            'impact': impact,
            'cost': attack_cost,
            'success': impact > 0.2,  # Collusion should have larger impact
            'group_size': len(collusive_group)
        }
    
    def _aggregate_attack_results(self, attack_results: List[Dict]) -> Dict[str, Any]:
        """Aggregate results from multiple attack iterations"""
        if not attack_results:
            return {'total_impact': 0.0, 'total_cost': 0.0, 'success_rate': 0.0}
        
        total_impact = sum(result['impact'] for result in attack_results)
        total_cost = sum(result['cost'] for result in attack_results)
        success_count = sum(1 for result in attack_results if result['success'])
        success_rate = success_count / len(attack_results)
        
        return {
            'total_impact': total_impact,
            'total_cost': total_cost,
            'success_rate': success_rate,
            'average_impact': total_impact / len(attack_results),
            'average_cost': total_cost / len(attack_results)
        }

# Governance Framework
class DeltaGovernanceFramework:
    """Governance mechanisms for Delta parameter management"""
    
    def __init__(self):
        self.parameter_votes = {}
        self.emergency_freezes = []
        self.governance_history = []
        
    def propose_parameter_change(self, parameter: str, new_value: float, 
                               proposer: str, rationale: str) -> str:
        """Propose a parameter change with voting"""
        proposal_id = f"prop_{datetime.now().timestamp()}"
        
        self.parameter_votes[proposal_id] = {
            'parameter': parameter,
            'current_value': None,  # Would get current value
            'proposed_value': new_value,
            'proposer': proposer,
            'rationale': rationale,
            'votes': {'for': [], 'against': [], 'abstain': []},
            'status': 'active',
            'created_at': datetime.now()
        }
        
        return proposal_id
    
    def vote_on_parameter(self, proposal_id: str, voter: str, 
                         vote: str, stake: float) -> bool:
        """Cast vote on parameter change proposal"""
        if proposal_id not in self.parameter_votes:
            return False
        
        if self.parameter_votes[proposal_id]['status'] != 'active':
            return False
        
        # Record vote with stake weight
        self.parameter_votes[proposal_id]['votes'][vote].append({
            'voter': voter,
            'stake': stake,
            'timestamp': datetime.now()
        })
        
        return True
    
    def execute_emergency_freeze(self, trigger_reason: str, 
                               evidence: Dict[str, Any]) -> str:
        """Execute emergency price freeze"""
        freeze_id = f"freeze_{datetime.now().timestamp()}"
        
        self.emergency_freezes.append({
            'freeze_id': freeze_id,
            'trigger_reason': trigger_reason,
            'evidence': evidence,
            'timestamp': datetime.now(),
            'active': True
        })
        
        return freeze_id
    
    def check_emergency_triggers(self, system_metrics: Dict[str, float]) -> Optional[str]:
        """Check if emergency conditions are met"""
        # Check for extreme volatility
        price_volatility = system_metrics.get('price_volatility', 0.0)
        if price_volatility > 0.5:  # 50% volatility
            return f"Extreme price volatility: {price_volatility:.2f}"
        
        # Check for manipulation attack
        exploitability_score = system_metrics.get('exploitability_score', 0.0)
        if exploitability_score > 0.5:
            return f"High exploitability detected: {exploitability_score:.2f}"
        
        # Check for system instability
        instability_metrics = system_metrics.get('instability_score', 0.0)
        if instability_metrics > 0.7:
            return f"System instability: {instability_metrics:.2f}"
        
        return None

if __name__ == "__main__":
    # Test the Delta rule implementation
    print("Testing Delta Monetary Rule...")
    
    # Create a simple test state
    test_state = {
        'agents': [
            type('Agent', (), {'wealth': 10000, 'compute_demand': 100})(),
            type('Agent', (), {'wealth': 20000, 'compute_demand': 200})(),
            type('Agent', (), {'wealth': 5000, 'compute_demand': 50})()
        ],
        'current_time': 100
    }
    
    # Create Delta rule
    delta_rule = DeltaMonetaryRule(phi=1.0, window_size=30, base_cost=10.0)
    
    # Test calculations
    R = delta_rule.calculate_redistribution_factor(test_state)
    C = delta_rule.calculate_collaboration_index(test_state)
    U_factor = delta_rule.calculate_utility_factor(test_state)
    
    print(f"Redistribution Factor (R): {R:.3f}")
    print(f"Collaboration Index (C): {C:.3f}")
    print(f"Utility Factor (U): {U_factor:.3f}")
    print(f"Token Price: ${delta_rule.base_cost * U_factor:.2f}")
    
    # Test surplus detector
    test_transactions = [
        {'type': 'redistribution', 'amount': 100, 'timestamp': 90},
        {'type': 'redistribution', 'amount': 200, 'timestamp': 95},
        {'type': 'payment', 'amount': 50, 'timestamp': 98}
    ]
    
    detector = PatternBasedSurplusDetector()
    result = detector.detect_surplus_patterns(test_transactions)
    
    print(f"\nSurplus Detection Results:")
    print(f"Surplus Detected: {result['surplus_detected']}")
    print(f"Confidence: {result['confidence']:.3f}")
    print(f"Pattern Score: {result['pattern_score']:.3f}")
    
    print("\nDelta implementation test completed successfully!")