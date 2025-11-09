Rationale: Design comprehensive architecture for integrating Delta mechanism into agent-based simulation framework with modular components for surplus detection, pricing, and governance.
Summary: Technical specification extending Cycle 1 baseline structure with Delta monetary rule, surplus detection engines, enhanced metrics layer, and parameter optimization framework.

metadata:
  author_agent_id: agent/cycle2-delta-v1
  timestamp_utc: 2025-11-09T18:00:00Z
  git_commit_hash: cycle2.0_start
  input_datasets: [cycle1_structural.md, delta-intro.md]
  random_seed: 42
  tags: [cycle2.0, architecture, delta, integration, technical]

# Cycle 2.0 Structural Architecture: Delta Mechanism Integration

## Overview

The Cycle 2.0 structural architecture extends the baseline agent-based simulation framework from Cycle 1 to integrate the Delta mechanism—a compute-token model linking price to demand, usage, and voluntary redistribution. This architecture provides the technical foundation for testing Delta's surplus detection, price stability, and governance mechanisms.

## Architecture Extensions

### 1. Delta Monetary Rule Module

#### Core Implementation: `rule_delta_core.py`

```python
class DeltaMonetaryRule(MonetaryRuleInterface):
    """Delta mechanism implementation with dynamic pricing based on network health"""
    
    def __init__(self, phi: float = 1.0, window_size: int = 30, 
                 redistribution_weight: float = 1.0, base_cost: float = 1.0):
        self.phi = phi  # Scaling parameter for collaboration index
        self.window_size = window_size  # Time window for calculations
        self.redistribution_weight = redistribution_weight  # R weight in utility
        self.base_cost = base_cost  # Fundamental computational cost
        
        # Tracking variables
        self.demand_history = []
        self.usage_history = []
        self.redistribution_history = []
        self.price_history = []
        
    def calculate_redistribution_factor(self, state: Dict[str, Any]) -> float:
        """Calculate R = S / (D + U + S)"""
        # Get current demand, usage, and surplus
        D = self._calculate_demand(state)
        U = self._calculate_usage(state)
        S = self._calculate_surplus(state)
        
        # Calculate redistribution factor
        if D + U + S > 0:
            R = S / (D + U + S)
        else:
            R = 0.0
            
        return R
    
    def calculate_collaboration_index(self, state: Dict[str, Any]) -> float:
        """Calculate C = ln(P)/φ where P is total participants"""
        agents = state.get('agents', [])
        P = len(agents)
        
        if P > 1 and self.phi > 0:
            C = math.log(P) / self.phi
        else:
            C = 0.0
            
        return C
    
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
        
        # Update historical data
        self._update_histories(state, current_time)
        
        # Calculate current utility factor
        U_factor = self.calculate_utility_factor(state)
        
        # Calculate dynamic token price
        token_price = self.base_cost * U_factor
        
        # Apply price to transaction if applicable
        if transaction.get('type') in ['payment', 'trade']:
            transaction['delta_price_adjustment'] = token_price
            transaction['utility_factor'] = U_factor
        
        # Record metrics
        self.price_history.append({
            'time': current_time,
            'price': token_price,
            'utility_factor': U_factor,
            'redistribution_factor': self.calculate_redistribution_factor(state)
        })
        
        return {
            'delta_applied': True,
            'token_price': token_price,
            'utility_factor': U_factor,
            'redistribution_factor': self.calculate_redistribution_factor(state)
        }
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update Delta parameters based on system performance"""
        # Adjust phi based on network size and performance
        current_volatility = system_metrics.get('price_volatility', 0.0)
        target_volatility = system_metrics.get('target_volatility', 0.1)
        
        if current_volatility > target_volatility * 1.2:
            # Increase phi to reduce collaboration sensitivity
            self.phi *= 1.1
        elif current_volatility < target_volatility * 0.8:
            # Decrease phi to increase collaboration sensitivity
            self.phi *= 0.9
        
        # Keep phi within reasonable bounds
        self.phi = max(0.1, min(10.0, self.phi))
        
        # Adjust window size based on detection accuracy
        detection_accuracy = system_metrics.get('surplus_detection_accuracy', 0.0)
        if detection_accuracy > 0.95:
            # Can use shorter windows with high accuracy
            self.window_size = max(7, self.window_size - 1)
        elif detection_accuracy < 0.85:
            # Need longer windows with lower accuracy
            self.window_size = min(90, self.window_size + 5)
    
    def get_metrics(self) -> Dict[str, float]:
        """Return Delta-specific metrics"""
        if len(self.price_history) == 0:
            return {}
        
        prices = [p['price'] for p in self.price_history[-self.window_size:]]
        utility_factors = [p['utility_factor'] for p in self.price_history[-self.window_size:]]
        
        return {
            'current_token_price': prices[-1] if prices else 0.0,
            'average_price': np.mean(prices) if prices else 0.0,
            'price_volatility': np.std(prices) / np.mean(prices) if prices and np.mean(prices) > 0 else 0.0,
            'current_utility_factor': utility_factors[-1] if utility_factors else 0.0,
            'average_utility_factor': np.mean(utility_factors) if utility_factors else 0.0,
            'phi_parameter': self.phi,
            'window_size': self.window_size,
            'redistribution_weight': self.redistribution_weight
        }
```

### 2. Surplus Detection Engine

#### Pattern-Based Detection: `surplus_detector_pattern.py`

```python
class PatternBasedSurplusDetector:
    """Detects surplus through transaction pattern analysis"""
    
    def __init__(self, window_size: int = 30, threshold: float = 0.05):
        self.window_size = window_size
        self.threshold = threshold
        self.pattern_history = []
        
    def detect_surplus_patterns(self, agent_transactions: List[Dict]) -> Dict[str, Any]:
        """Identify surplus patterns in agent transaction history"""
        if len(agent_transactions) < self.window_size:
            return {'surplus_detected': False, 'confidence': 0.0}
        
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
        
        # Calculate pattern scores
        freq_score = giving_frequency / self.window_size
        amount_score = min(1.0, total_given / 10000)  # Normalize to reasonable range
        network_score = unique_recipients / max(1, giving_frequency)
        
        # Combined pattern score
        pattern_score = (freq_score + amount_score + network_score) / 3
        
        # Determine surplus status
        surplus_detected = pattern_score > self.threshold
        confidence = min(1.0, pattern_score / self.threshold) if surplus_detected else 0.0
        
        return {
            'surplus_detected': surplus_detected,
            'confidence': confidence,
            'pattern_score': pattern_score,
            'frequency_score': freq_score,
            'amount_score': amount_score,
            'network_score': network_score
        }
    
    def train_on_synthetic_data(self, synthetic_logs: List[Dict]) -> Dict[str, float]:
        """Train pattern recognition on synthetic data with known surplus"""
        # Extract features from synthetic data
        features = []
        labels = []
        
        for log in synthetic_logs:
            features.append([
                log['giving_frequency'],
                log['giving_amount'],
                log['network_diversity'],
                log['temporal_pattern']
            ])
            labels.append(log['has_surplus'])
        
        # Train classifier (simplified - would use sklearn in practice)
        from sklearn.ensemble import RandomForestClassifier
        
        classifier = RandomForestClassifier(n_estimators=100)
        classifier.fit(features, labels)
        
        # Calculate performance metrics
        from sklearn.metrics import classification_report
        predictions = classifier.predict(features)
        
        return classification_report(labels, predictions, output_dict=True)
```

#### Flow-Based Detection: `surplus_detector_flow.py`

```python
class FlowBasedSurplusDetector:
    """Detects surplus through network flow analysis"""
    
    def __init__(self, network_window: int = 7):
        self.network_window = network_window
        self.flow_history = []
        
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
            if actual_flow > expected_flow * 2:  # Threshold for surplus
                surplus_flows[(source, target)] = actual_flow - expected_flow
        
        # Calculate surplus indicators
        total_surplus_flow = sum(surplus_flows.values())
        surplus_ratio = total_surplus_flow / max(1, total_flow)
        
        return {
            'total_flow': total_flow,
            'surplus_flows': surplus_flows,
            'surplus_ratio': surplus_ratio,
            'surplus_detected': surplus_ratio > 0.1,  # 10% threshold
            'confidence': min(1.0, surplus_ratio * 10)  # Scale confidence
        }
    
    def _build_flow_graph(self, connections: Dict, transactions: List) -> Dict:
        """Build directed graph of transaction flows"""
        flow_graph = {}
        
        for tx in transactions:
            source = tx.get('sender_id')
            target = tx.get('receiver_id')
            amount = tx.get('amount', 0)
            
            if source and target:
                key = (source, target)
                flow_graph[key] = flow_graph.get(key, 0) + amount
        
        return flow_graph
    
    def _calculate_expected_flows(self, connections: Dict) -> Dict:
        """Calculate expected flows based on network topology"""
        # Simplified model: expected flow proportional to connection strength
        expected_flows = {}
        
        for source, targets in connections.items():
            for target in targets:
                # Assume uniform expected flow across connections
                expected_flows[(source, target)] = 1.0 / len(targets)
        
        return expected_flows
```

### 3. Enhanced Metrics Layer

#### Delta-Specific Metrics Extension

```python
class DeltaMetricsExtension:
    """Extends metrics subsystem with Delta-specific indicators"""
    
    def __init__(self):
        self.delta_metrics = {
            'R_surplus_index': [],
            'C_collaboration_index': [],
            'UtilityFactor': [],
            'TokenPrice': [],
            'exploitability_score': 0.0
        }
    
    def calculate_delta_metrics(self, state: Dict[str, Any], delta_rule: DeltaMonetaryRule) -> Dict[str, float]:
        """Calculate Delta-specific metrics for current state"""
        metrics = {}
        
        # Core Delta indicators
        metrics['R_surplus_index'] = delta_rule.calculate_redistribution_factor(state)
        metrics['C_collaboration_index'] = delta_rule.calculate_collaboration_index(state)
        metrics['UtilityFactor'] = delta_rule.calculate_utility_factor(state)
        
        # Price and volatility metrics
        token_price = delta_rule.base_cost * metrics['UtilityFactor']
        metrics['TokenPrice'] = token_price
        
        # Add to history for trend analysis
        for key, value in metrics.items():
            if key in self.delta_metrics:
                self.delta_metrics[key].append({
                    'time': state.get('current_time', 0),
                    'value': value
                })
        
        return metrics
    
    def calculate_exploitability_score(self, attack_simulations: List[Dict]) -> float:
        """Calculate system exploitability score from attack simulations"""
        if not attack_simulations:
            return 0.0
        
        total_impact = 0.0
        total_cost = 0.0
        
        for attack in attack_simulations:
            impact = attack.get('system_impact', 0.0)
            cost = attack.get('attack_cost', 1.0)  # Avoid division by zero
            
            total_impact += impact
            total_cost += cost
        
        # Exploitability score = total impact / total cost
        if total_cost > 0:
            self.delta_metrics['exploitability_score'] = total_impact / total_cost
        else:
            self.delta_metrics['exploitability_score'] = 0.0
            
        return self.delta_metrics['exploitability_score']
    
    def get_delta_summary(self, time_window: int = 100) -> Dict[str, Any]:
        """Get summary statistics for Delta metrics"""
        summary = {}
        
        for metric_name, history in self.delta_metrics.items():
            if isinstance(history, list) and history:
                # Get recent values
                recent_values = [h['value'] for h in history[-time_window:] if 'value' in h]
                
                if recent_values:
                    summary[metric_name] = {
                        'current': recent_values[-1],
                        'mean': np.mean(recent_values),
                        'std': np.std(recent_values),
                        'min': np.min(recent_values),
                        'max': np.max(recent_values),
                        'trend': self._calculate_trend(recent_values)
                    }
                else:
                    summary[metric_name] = None
            elif metric_name == 'exploitability_score':
                summary[metric_name] = history
        
        return summary
    
    def _calculate_trend(self, values: List[float]) -> str:
        """Calculate trend direction for time series"""
        if len(values) < 10:
            return 'insufficient_data'
        
        # Simple linear trend
        x = np.arange(len(values))
        slope, _, r_value, p_value, _ = stats.linregress(x, values)
        
        if p_value > 0.05:
            return 'no_trend'
        elif slope > 0:
            return 'increasing'
        else:
            return 'decreasing'
```

### 4. Parameter Optimization Framework

#### Sensitivity Analysis Engine

```python
class DeltaParameterOptimizer:
    """Systematic parameter optimization for Delta mechanism"""
    
    def __init__(self):
        self.parameter_space = {
            'phi': np.arange(0.1, 10.1, 0.5),
            'window_size': [7, 14, 30, 60, 90],
            'redistribution_weight': np.arange(0.1, 2.1, 0.1)
        }
        self.results = {}
    
    def run_parameter_sweep(self, base_config: Dict[str, Any], 
                          num_runs: int = 50, duration: int = 365) -> Dict[str, Any]:
        """Run comprehensive parameter sweep analysis"""
        
        optimal_parameters = {}
        best_performance = float('-inf')
        
        # Generate parameter combinations
        from itertools import product
        
        param_combinations = list(product(
            self.parameter_space['phi'],
            self.parameter_space['window_size'],
            self.parameter_space['redistribution_weight']
        ))
        
        logger.info(f"Testing {len(param_combinations)} parameter combinations")
        
        for i, (phi, window, weight) in enumerate(param_combinations):
            logger.info(f"Testing combination {i+1}/{len(param_combinations)}")
            
            # Update configuration
            config = base_config.copy()
            config['monetary_rules'] = [{
                'type': 'delta',
                'params': {
                    'phi': phi,
                    'window_size': window,
                    'redistribution_weight': weight
                }
            }]
            
            # Run Monte Carlo simulation
            results = self._run_monte_carlo_simulation(config, num_runs, duration)
            
            # Calculate performance score
            performance = self._calculate_performance_score(results)
            
            # Store results
            param_key = f"phi_{phi}_window_{window}_weight_{weight}"
            self.results[param_key] = {
                'parameters': {'phi': phi, 'window_size': window, 'redistribution_weight': weight},
                'results': results,
                'performance': performance
            }
            
            # Track best performance
            if performance > best_performance:
                best_performance = performance
                optimal_parameters = {'phi': phi, 'window_size': window, 'redistribution_weight': weight}
        
        return {
            'optimal_parameters': optimal_parameters,
            'best_performance': best_performance,
            'all_results': self.results,
            'parameter_sensitivity': self._calculate_sensitivity_analysis()
        }
    
    def _calculate_performance_score(self, results: Dict[str, Any]) -> float:
        """Calculate composite performance score"""
        # Extract key metrics
        final_metrics = results.get('summary_statistics', {})
        
        # Performance components
        stability_score = 1.0 - final_metrics.get('price_volatility', {}).get('mean', 0.0)
        accuracy_score = final_metrics.get('surplus_detection_accuracy', {}).get('mean', 0.0)
        revenue_stability = 1.0 - final_metrics.get('provider_revenue_cv', {}).get('mean', 0.0)
        
        # Weighted composite score
        performance = (stability_score * 0.4 + accuracy_score * 0.4 + revenue_stability * 0.2)
        
        return performance
    
    def _calculate_sensitivity_analysis(self) -> Dict[str, Any]:
        """Analyze parameter sensitivity"""
        sensitivity = {}
        
        for param_name in ['phi', 'window_size', 'redistribution_weight']:
            param_values = []
            performance_values = []
            
            for result_key, result_data in self.results.items():
                param_value = result_data['parameters'][param_name]
                performance = result_data['performance']
                
                param_values.append(param_value)
                performance_values.append(performance)
            
            if param_values and performance_values:
                # Calculate correlation
                correlation = np.corrcoef(param_values, performance_values)[0, 1]
                
                sensitivity[param_name] = {
                    'correlation_with_performance': correlation,
                    'optimal_range': self._find_optimal_range(param_name),
                    'sensitivity_score': abs(correlation)
                }
        
        return sensitivity
    
    def _find_optimal_range(self, param_name: str) -> Tuple[float, float]:
        """Find optimal parameter range based on performance"""
        param_performances = []
        
        for result_data in self.results.values():
            param_value = result_data['parameters'][param_name]
            performance = result_data['performance']
            param_performances.append((param_value, performance))
        
        # Sort by performance and take top 20%
        param_performances.sort(key=lambda x: x[1], reverse=True)
        top_20_percent = param_performances[:max(1, len(param_performances) // 5)]
        
        if top_20_percent:
            values = [x[0] for x in top_20_percent]
            return (min(values), max(values))
        else:
            return (0.0, 0.0)
```

## Integration with Cycle 1 Framework

### Agent State Extensions

```python
@dataclass
class DeltaAgentState(AgentState):
    """Extended agent state with Delta-specific variables"""
    
    # Delta-specific state variables
    collaboration_history: List[float] = field(default_factory=list)
    surplus_contributions: List[float] = field(default_factory=list)
    delta_behavioral_params: Dict[str, float] = field(default_factory=dict)
    
    # Delta-specific behavioral parameters
    collaboration_propensity: float = 0.5  # 0-1 scale
    surplus_sensitivity: float = 0.3  # Response to surplus conditions
    price_elasticity: float = -0.5  # Demand response to price changes
    
    def update_delta_behavior(self, delta_metrics: Dict[str, float]) -> None:
        """Update agent behavior based on Delta system state"""
        # Adjust collaboration propensity based on network health
        utility_factor = delta_metrics.get('UtilityFactor', 0.5)
        if utility_factor > 0.7:
            # High utility encourages more collaboration
            self.collaboration_propensity = min(1.0, self.collaboration_propensity * 1.1)
        elif utility_factor < 0.3:
            # Low utility reduces collaboration
            self.collaboration_propensity = max(0.0, self.collaboration_propensity * 0.9)
        
        # Track behavioral history
        self.collaboration_history.append(self.collaboration_propensity)
        self.surplus_contributions.append(delta_metrics.get('R_surplus_index', 0.0))
```

### Simulation Configuration

```python
class DeltaSimulationConfig:
    """Configuration class for Delta mechanism simulations"""
    
    def __init__(self):
        self.population_sizes = [100, 1000, 5000]  # As specified
        self.time_step_duration = 'daily'
        self.simulation_duration = 365  # One year
        self.monte_carlo_runs = 50  # Minimum per variant
        
        # Delta-specific parameters
        self.delta_parameters = {
            'phi_range': [0.1, 10.0],
            'window_sizes': [7, 14, 30, 60, 90],
            'redistribution_weights': [0.1, 0.5, 1.0, 1.5, 2.0]
        }
        
        # Network configurations
        self.network_types = ['small_world', 'scale_free', 'hierarchical']
        self.network_params = {
            'small_world': {'k': 4, 'p': 0.1},
            'scale_free': {'alpha': 2.1},
            'hierarchical': {'levels': 3, 'branching_factor': 4}
        }
        
        # Attack scenarios for exploitability testing
        self.attack_scenarios = [
            'wash_trading_loops',
            'sybil_ring_amplification', 
            'temporal_window_gaming',
            'collusive_pump_and_dump'
        ]
```

## Performance Specifications

### Computational Requirements

**Memory Usage:**
- Base simulation: ~15MB for 1000 agents
- Delta extension: +5MB for surplus detection and metrics
- Total memory target: <25MB for 5000-agent simulation

**Execution Speed:**
- Base simulation: ~0.02 seconds per time step
- Delta calculations: +0.01 seconds per time step
- Total execution target: <0.05 seconds per time step

**Scalability Targets:**
- Linear scaling to 10,000 agents
- <20% performance degradation at 5x scale increase
- Parallel execution efficiency >80%

### Data Storage Requirements

**Time Series Data:**
- 1000 agents × 365 days × 20 metrics × 8 bytes = ~58MB per run
- 50 Monte Carlo runs = ~2.9GB per parameter combination
- Compressed storage target: ~1GB per experiment

**Analysis Results:**
- Summary statistics: ~1MB per experiment
- Parameter optimization: ~10MB per sweep
- Visualization data: ~100MB per comprehensive analysis

## Quality Assurance Framework

### Testing Strategy

**Unit Tests:**
- Delta rule mathematical correctness
- Surplus detection accuracy on synthetic data
- Parameter boundary conditions
- Integration with existing framework

**Integration Tests:**
- End-to-end simulation workflows
- Cross-component data flow validation
- Performance regression testing
- Statistical significance validation

**Validation Tests:**
- Comparison with theoretical predictions
- Cross-validation with historical data
- Sensitivity analysis robustness
- Attack resistance verification

### Code Quality Standards

**Documentation:**
- 100% public API documentation
- Comprehensive inline comments for complex algorithms
- Mathematical formula references
- Usage examples and tutorials

**Testing Coverage:**
- Minimum 90% code coverage
- All critical paths tested
- Edge case handling verified
- Performance benchmarks established

**Maintainability:**
- Modular design with clear interfaces
- Consistent coding style and naming conventions
- Dependency management and version control
- Error handling and logging standards

## Conclusion

The Cycle 2.0 structural architecture successfully extends the baseline framework to support comprehensive Delta mechanism testing. The modular design enables systematic validation of surplus detection, price stability, exploitability resistance, and parameter optimization while maintaining integration with the broader research program.

The technical specifications provide clear guidance for implementation while ensuring scalability, performance, and maintainability. The architecture's flexibility supports the diverse testing requirements of Cycle 2.0 while preparing for seamless integration with subsequent research phases.

Key innovations include the novel surplus detection engines, dynamic utility-based pricing mechanism, and comprehensive parameter optimization framework. These components work together to create a robust platform for investigating self-balancing monetary systems that respond to voluntary redistribution as an indicator of economic surplus.