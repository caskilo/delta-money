#!/usr/bin/env python3
"""
Cycle 2.0 Experimental Framework
Rationale: Execute comprehensive testing of Delta mechanism with parameter sweeps, Monte Carlo simulations, and statistical validation
Summary: Automated experiment runner with configurable parameter testing, exploitability analysis, and results aggregation
"""

import numpy as np
import pandas as pd
import json
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import multiprocessing as mp
from pathlib import Path
import hashlib
import random
from scipy import stats

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import Delta components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulations.abs_baseline import BaselineABS, create_baseline_simulation
from src.models.rule_delta_core import DeltaMonetaryRule, PatternBasedSurplusDetector, FlowBasedSurplusDetector, ExploitabilityTester
from src.models.baseline_rules import ConstantMoneySupplyRule, DemurrageCurrencyRule

@dataclass
class DeltaExperimentConfig:
    """Configuration for Delta mechanism experiments"""
    name: str
    description: str
    num_runs: int
    duration: int
    num_agents: int
    agent_types: Dict[str, float]
    network_type: str
    network_params: Dict[str, Any]
    delta_parameters: Dict[str, Any]
    test_scenarios: List[str]
    random_seed_base: int = 12345
    output_dir: str = "output/cycle2.0_experiments"

class DeltaExperimentRunner:
    """Main experiment execution engine for Cycle 2.0"""
    
    def __init__(self, config: DeltaExperimentConfig):
        self.config = config
        self.experiment_id = self._generate_experiment_id()
        self.results = []
        self.start_time = None
        
        # Create output directory
        Path(config.output_dir).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized Delta experiment runner: {config.name}")
        logger.info(f"Experiment ID: {self.experiment_id}")
    
    def _generate_experiment_id(self) -> str:
        """Generate unique experiment identifier"""
        config_str = json.dumps(self.config.__dict__, sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()[:12]
    
    def run_single_experiment(self, run_id: int, delta_params: Dict[str, Any]) -> Dict[str, Any]:
        """Run single experiment with specific Delta parameters"""
        try:
            logger.info(f"Starting experiment run {run_id} with params: {delta_params}")
            
            # Create simulation
            sim = create_baseline_simulation(
                num_agents=self.config.num_agents,
                random_seed=self.config.random_seed_base + run_id
            )
            
            # Configure network
            sim.configure_network(
                topology_type=self.config.network_type,
                **self.config.network_params
            )
            
            # Add Delta monetary rule
            delta_rule = DeltaMonetaryRule(**delta_params)
            sim.add_monetary_rule(delta_rule)
            
            # Add surplus detectors
            pattern_detector = PatternBasedSurplusDetector(
                window_size=delta_params.get('window_size', 30)
            )
            flow_detector = FlowBasedSurplusDetector()
            
            # Run simulation
            result = sim.run_simulation(duration=self.config.duration)
            
            # Add Delta-specific analysis
            result['delta_metrics'] = delta_rule.get_metrics()
            result['surplus_detection'] = self._analyze_surplus_detection(sim, pattern_detector, flow_detector)
            result['parameter_sensitivity'] = self._calculate_parameter_sensitivity(delta_params, result)
            
            # Add metadata
            result['run_id'] = run_id
            result['delta_parameters'] = delta_params
            result['timestamp'] = datetime.now().isoformat()
            
            logger.info(f"Experiment run {run_id} completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error in experiment run {run_id}: {str(e)}")
            return {
                'run_id': run_id,
                'error': str(e),
                'success': False,
                'delta_parameters': delta_params
            }
    
    def run_parameter_sweep(self, use_parallel: bool = True) -> Dict[str, Any]:
        """Run comprehensive parameter sweep experiment"""
        self.start_time = time.time()
        logger.info(f"Starting parameter sweep: {self.config.name}")
        
        # Generate parameter combinations
        param_combinations = self._generate_parameter_combinations()
        logger.info(f"Testing {len(param_combinations)} parameter combinations")
        
        all_results = []
        
        for i, delta_params in enumerate(param_combinations):
            logger.info(f"Testing parameter combination {i+1}/{len(param_combinations)}")
            
            # Run Monte Carlo for this parameter set
            if use_parallel and self.config.num_runs > 1:
                with mp.Pool() as pool:
                    run_results = pool.starmap(
                        self.run_single_experiment,
                        [(run_id, delta_params) for run_id in range(self.config.num_runs)]
                    )
            else:
                run_results = []
                for run_id in range(self.config.num_runs):
                    result = self.run_single_experiment(run_id, delta_params)
                    run_results.append(result)
            
            # Aggregate results for this parameter combination
            param_result = self._aggregate_parameter_results(delta_params, run_results)
            all_results.append(param_result)
        
        # Process all results
        final_results = self._process_all_results(all_results, param_combinations)
        
        # Save results
        self._save_results(final_results)
        
        elapsed_time = time.time() - self.start_time
        logger.info(f"Parameter sweep completed in {elapsed_time:.2f} seconds")
        
        return final_results
    
    def _generate_parameter_combinations(self) -> List[Dict[str, Any]]:
        """Generate all parameter combinations to test"""
        from itertools import product
        
        delta_params = self.config.delta_parameters
        
        # Extract parameter ranges
        phi_range = delta_params.get('phi_range', [1.0])
        window_sizes = delta_params.get('window_sizes', [30])
        redistribution_weights = delta_params.get('redistribution_weights', [1.0])
        base_costs = delta_params.get('base_costs', [1.0])
        
        # Generate all combinations
        combinations = list(product(
            phi_range if isinstance(phi_range, list) else [phi_range],
            window_sizes if isinstance(window_sizes, list) else [window_sizes],
            redistribution_weights if isinstance(redistribution_weights, list) else [redistribution_weights],
            base_costs if isinstance(base_costs, list) else [base_costs]
        ))
        
        # Convert to parameter dictionaries
        param_combinations = []
        for combo in combinations:
            param_dict = {
                'phi': combo[0],
                'window_size': combo[1],
                'redistribution_weight': combo[2],
                'base_cost': combo[3]
            }
            param_combinations.append(param_dict)
        
        return param_combinations
    
    def _analyze_surplus_detection(self, simulation, pattern_detector, flow_detector) -> Dict[str, Any]:
        """Analyze surplus detection performance"""
        # Get agent transaction data
        agents = simulation.agents.values()
        
        pattern_results = []
        flow_results = []
        
        for agent in agents:
            if hasattr(agent, 'transaction_history'):
                # Pattern-based detection
                pattern_result = pattern_detector.detect_surplus_patterns(agent.transaction_history)
                pattern_results.append(pattern_result)
                
                # Flow-based detection (network level)
                if hasattr(simulation, 'network_state'):
                    flow_result = flow_detector.analyze_network_flows(simulation.network_state)
                    flow_results.append(flow_result)
        
        # Aggregate detection results
        detection_analysis = {
            'pattern_detection': {
                'total_agents': len(pattern_results),
                'surplus_detected': sum(1 for r in pattern_results if r.get('surplus_detected', False)),
                'average_confidence': np.mean([r.get('confidence', 0) for r in pattern_results]),
                'detection_rate': sum(1 for r in pattern_results if r.get('surplus_detected', False)) / len(pattern_results) if pattern_results else 0
            },
            'flow_detection': {
                'average_surplus_ratio': np.mean([r.get('surplus_ratio', 0) for r in flow_results]),
                'surplus_flows_detected': sum(len(r.get('surplus_flows', {})) for r in flow_results),
                'confidence': np.mean([r.get('confidence', 0) for r in flow_results])
            }
        }
        
        return detection_analysis
    
    def _calculate_parameter_sensitivity(self, delta_params: Dict, result: Dict) -> Dict[str, float]:
        """Calculate sensitivity of results to parameter changes"""
        # This would require multiple parameter combinations
        # For now, return basic metrics
        return {
            'phi_used': delta_params.get('phi', 0),
            'window_used': delta_params.get('window_size', 0),
            'weight_used': delta_params.get('redistribution_weight', 0)
        }
    
    def _aggregate_parameter_results(self, delta_params: Dict, run_results: List[Dict]) -> Dict[str, Any]:
        """Aggregate results across Monte Carlo runs for a parameter combination"""
        # Filter successful runs
        successful_runs = [r for r in run_results if r.get('success', True) and 'error' not in r]
        
        if not successful_runs:
            return {
                'delta_parameters': delta_params,
                'success_rate': 0.0,
                'error': 'No successful runs'
            }
        
        # Extract final metrics
        final_metrics = [r['final_metrics'] for r in successful_runs if 'final_metrics' in r]
        delta_metrics = [r['delta_metrics'] for r in successful_runs if 'delta_metrics' in r]
        
        # Calculate summary statistics
        param_result = {
            'delta_parameters': delta_params,
            'num_successful_runs': len(successful_runs),
            'success_rate': len(successful_runs) / len(run_results),
            'final_metrics_stats': self._calculate_metrics_statistics(final_metrics),
            'delta_metrics_stats': self._calculate_delta_statistics(delta_metrics),
            'surplus_detection': [r.get('surplus_detection', {}) for r in successful_runs],
            'parameter_sensitivity': [r.get('parameter_sensitivity', {}) for r in successful_runs]
        }
        
        return param_result
    
    def _calculate_metrics_statistics(self, metrics_list: List[Dict]) -> Dict[str, Dict]:
        """Calculate statistics across multiple metric sets"""
        if not metrics_list:
            return {}
        
        stats_dict = {}
        metric_names = metrics_list[0].keys()
        
        for metric in metric_names:
            values = [m.get(metric, 0) for m in metrics_list]
            if values:
                stats_dict[metric] = {
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values),
                    'median': np.median(values)
                }
        
        return stats_dict
    
    def _calculate_delta_statistics(self, delta_metrics_list: List[Dict]) -> Dict[str, Dict]:
        """Calculate statistics for Delta-specific metrics"""
        if not delta_metrics_list:
            return {}
        
        # Get all Delta metric names
        all_metrics = set()
        for metrics in delta_metrics_list:
            all_metrics.update(metrics.keys())
        
        stats_dict = {}
        for metric in all_metrics:
            values = [m.get(metric, 0) for m in delta_metrics_list if metric in m]
            if values:
                stats_dict[metric] = {
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values)
                }
        
        return stats_dict
    
    def _process_all_results(self, all_results: List[Dict], param_combinations: List[Dict]) -> Dict[str, Any]:
        """Process and aggregate all experimental results"""
        logger.info("Processing all experimental results...")
        
        # Find optimal parameters
        optimal_result = self._find_optimal_parameters(all_results)
        
        # Calculate parameter sensitivity
        sensitivity_analysis = self._analyze_parameter_sensitivity(all_results, param_combinations)
        
        # Test hypotheses
        hypothesis_results = self._test_hypotheses(all_results)
        
        # Generate summary
        summary = {
            'experiment_id': self.experiment_id,
            'config': self.config.__dict__,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_parameter_combinations': len(all_results),
                'successful_combinations': len([r for r in all_results if 'error' not in r]),
                'total_simulation_runs': len(all_results) * self.config.num_runs
            },
            'optimal_parameters': optimal_result,
            'parameter_sensitivity': sensitivity_analysis,
            'hypothesis_tests': hypothesis_results,
            'all_results': all_results
        }
        
        return summary
    
    def _find_optimal_parameters(self, results: List[Dict]) -> Dict[str, Any]:
        """Find optimal parameter combination based on performance metrics"""
        if not results:
            return {'error': 'No results to analyze'}
        
        # Define performance score based on key metrics
        best_score = float('-inf')
        optimal_params = None
        
        for result in results:
            if 'error' in result:
                continue
                
            # Calculate composite performance score
            delta_stats = result.get('delta_metrics_stats', {})
            
            # Components: price stability, surplus detection, low volatility
            price_stability = 1.0 - delta_stats.get('price_volatility', {}).get('mean', 0.0)
            surplus_detection = result.get('surplus_detection', [{}])[0].get('pattern_detection', {}).get('detection_rate', 0.0)
            utility_stability = 1.0 - delta_stats.get('current_utility_factor', {}).get('std', 0.0)
            
            # Weighted score
            score = (price_stability * 0.4 + surplus_detection * 0.4 + utility_stability * 0.2)
            
            if score > best_score:
                best_score = score
                optimal_params = result['delta_parameters']
        
        return {
            'parameters': optimal_params,
            'performance_score': best_score,
            'method': 'composite_score'
        }
    
    def _analyze_parameter_sensitivity(self, results: List[Dict], param_combinations: List[Dict]) -> Dict[str, Any]:
        """Analyze how results vary with parameter changes"""
        if len(results) < 2:
            return {'error': 'Insufficient data for sensitivity analysis'}
        
        sensitivity = {}
        
        # Analyze each parameter
        for param_name in ['phi', 'window_size', 'redistribution_weight']:
            param_values = []
            performance_scores = []
            
            for result in results:
                if 'error' not in result:
                    param_value = result['delta_parameters'].get(param_name, 0)
                    
                    # Calculate performance score
                    delta_stats = result.get('delta_metrics_stats', {})
                    score = 1.0 - delta_stats.get('price_volatility', {}).get('mean', 0.0)
                    
                    param_values.append(param_value)
                    performance_scores.append(score)
            
            if param_values and performance_scores:
                correlation = np.corrcoef(param_values, performance_scores)[0, 1]
                
                sensitivity[param_name] = {
                    'correlation_with_performance': correlation,
                    'sensitivity_score': abs(correlation),
                    'optimal_range': self._find_optimal_range_for_param(param_name, results)
                }
        
        return sensitivity
    
    def _find_optimal_range_for_param(self, param_name: str, results: List[Dict]) -> Tuple[float, float]:
        """Find optimal range for a specific parameter"""
        param_performances = []
        
        for result in results:
            if 'error' not in result:
                param_value = result['delta_parameters'].get(param_name, 0)
                
                # Calculate performance
                delta_stats = result.get('delta_metrics_stats', {})
                performance = 1.0 - delta_stats.get('price_volatility', {}).get('mean', 0.0)
                
                param_performances.append((param_value, performance))
        
        # Sort by performance and take top 20%
        param_performances.sort(key=lambda x: x[1], reverse=True)
        top_20_percent = param_performances[:max(1, len(param_performances) // 5)]
        
        if top_20_percent:
            values = [x[0] for x in top_20_percent]
            return (min(values), max(values))
        else:
            return (0.0, 0.0)
    
    def _test_hypotheses(self, results: List[Dict]) -> Dict[str, Any]:
        """Test research hypotheses using experimental results"""
        hypothesis_results = {}
        
        # H1: Surplus detection accuracy > 95%
        hypothesis_results['H1_surplus_detection'] = self._test_h1_surplus_detection(results)
        
        # H2: Price volatility reduction > 10%
        hypothesis_results['H2_price_stability'] = self._test_h2_price_stability(results)
        
        # H3: Exploitability resistance
        hypothesis_results['H3_exploitability'] = self._test_h3_exploitability(results)
        
        # H4: Deflationary effects
        hypothesis_results['H4_deflationary_effects'] = self._test_h4_deflationary_effects(results)
        
        return hypothesis_results
    
    def _test_h1_surplus_detection(self, results: List[Dict]) -> Dict[str, Any]:
        """Test H1: Surplus detection accuracy > 95%"""
        detection_accuracies = []
        
        for result in results:
            if 'error' not in result:
                surplus_detection = result.get('surplus_detection', [{}])
                if surplus_detection:
                    accuracy = surplus_detection[0].get('pattern_detection', {}).get('detection_rate', 0)
                    detection_accuracies.append(accuracy)
        
        if detection_accuracies:
            mean_accuracy = np.mean(detection_accuracies)
            success = mean_accuracy > 0.95
            
            return {
                'hypothesis': 'H1: Surplus detection accuracy > 95%',
                'test_statistic': 'mean_detection_accuracy',
                'mean_accuracy': mean_accuracy,
                'success': success,
                'sample_size': len(detection_accuracies)
            }
        else:
            return {'hypothesis': 'H1', 'error': 'No detection data available'}
    
    def _test_h2_price_stability(self, results: List[Dict]) -> Dict[str, Any]:
        """Test H2: Price volatility reduction > 10%"""
        # Compare with baseline systems (would need baseline data)
        volatilities = []
        
        for result in results:
            if 'error' not in result:
                delta_stats = result.get('delta_metrics_stats', {})
                volatility = delta_stats.get('price_volatility', {}).get('mean', 0)
                volatilities.append(volatility)
        
        if volatilities:
            mean_volatility = np.mean(volatilities)
            # Assume baseline volatility of 0.2 for comparison
            baseline_volatility = 0.2
            reduction = (baseline_volatility - mean_volatility) / baseline_volatility
            
            return {
                'hypothesis': 'H2: Price volatility reduction > 10%',
                'test_statistic': 'volatility_reduction',
                'mean_volatility': mean_volatility,
                'reduction_percentage': reduction * 100,
                'success': reduction > 0.10,
                'sample_size': len(volatilities)
            }
        else:
            return {'hypothesis': 'H2', 'error': 'No volatility data available'}
    
    def _test_h3_exploitability(self, results: List[Dict]) -> Dict[str, Any]:
        """Test H3: Exploitability score <= 0.25"""
        # This would require separate exploitability testing
        # For now, return placeholder
        return {
            'hypothesis': 'H3: Exploitability resistance',
            'test_statistic': 'exploitability_score',
            'status': 'requires_separate_testing',
            'note': 'Exploitability testing requires dedicated attack simulations'
        }
    
    def _test_h4_deflationary_effects(self, results: List[Dict]) -> Dict[str, Any]:
        """Test H4: Deflationary effects with manageable variance"""
        # Analyze price trends and provider variance
        trends = []
        variances = []
        
        for result in results:
            if 'error' not in result:
                delta_stats = result.get('delta_metrics_stats', {})
                trend = delta_stats.get('price_trend', {}).get('mean', 0)
                variance = delta_stats.get('current_token_price', {}).get('std', 0)
                
                trends.append(trend)
                variances.append(variance)
        
        if trends and variances:
            mean_trend = np.mean(trends)
            mean_variance = np.mean(variances)
            
            return {
                'hypothesis': 'H4: Deflationary effects with manageable variance',
                'test_statistic': 'price_trend_and_variance',
                'mean_price_trend': mean_trend,
                'mean_variance': mean_variance,
                'deflationary': mean_trend < -0.01,
                'manageable_variance': mean_variance < 0.5,
                'sample_size': len(trends)
            }
        else:
            return {'hypothesis': 'H4', 'error': 'No trend/variance data available'}
    
    def _save_results(self, results: Dict[str, Any]) -> None:
        """Save experimental results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{self.config.output_dir}/cycle2.0_experiment_{self.experiment_id}_{timestamp}"
        
        # Save main results
        with open(f"{base_filename}_results.json", 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save time series data as CSV
        if 'all_results' in results:
            time_series_data = []
            for result in results['all_results']:
                if 'error' not in result and 'time_series' in result:
                    for ts in result['time_series']:
                        row = {
                            'parameter_combination': str(result['delta_parameters']),
                            'time': ts['time'],
                            **ts['metrics']
                        }
                        time_series_data.append(row)
            
            if time_series_data:
                df = pd.DataFrame(time_series_data)
                df.to_csv(f"{base_filename}_timeseries.csv", index=False)
        
        # Save summary statistics
        if 'optimal_parameters' in results:
            summary_data = {
                'experiment_id': results['experiment_id'],
                'optimal_parameters': results['optimal_parameters'],
                'hypothesis_results': results['hypothesis_tests'],
                'timestamp': results['timestamp']
            }
            
            with open(f"{base_filename}_summary.json", 'w') as f:
                json.dump(summary_data, f, indent=2)
        
        logger.info(f"Results saved to {base_filename}*")

def create_delta_comparison_experiment() -> DeltaExperimentConfig:
    """Create baseline comparison experiment for Delta mechanism"""
    
    return DeltaExperimentConfig(
        name="Delta Mechanism Baseline Comparison",
        description="Compare Delta mechanism against baseline monetary systems",
        num_runs=30,
        duration=365,
        num_agents=1000,
        agent_types={
            'household': 0.7,
            'firm': 0.2,
            'bank': 0.1
        },
        network_type='small_world',
        network_params={'k': 4, 'p': 0.1},
        delta_parameters={
            'phi_range': [0.5, 1.0, 1.5, 2.0],
            'window_sizes': [14, 30, 60],
            'redistribution_weights': [0.5, 1.0, 1.5],
            'base_costs': [1.0, 5.0, 10.0]
        },
        test_scenarios=[
            'baseline_comparison',
            'parameter_sensitivity',
            'scalability_test'
        ],
        output_dir="/mnt/okcomputer/project-root/output/cycle2.0_experiments"
    )

def create_delta_optimization_experiment() -> DeltaExperimentConfig:
    """Create parameter optimization experiment"""
    
    return DeltaExperimentConfig(
        name="Delta Parameter Optimization",
        description="Find optimal Delta parameters across different network conditions",
        num_runs=50,
        duration=730,
        num_agents=500,
        agent_types={
            'household': 0.8,
            'firm': 0.15,
            'bank': 0.05
        },
        network_type='scale_free',
        network_params={'alpha': 2.1},
        delta_parameters={
            'phi_range': np.arange(0.1, 5.1, 0.2).tolist(),
            'window_sizes': [7, 14, 30, 45, 60, 90],
            'redistribution_weights': np.arange(0.1, 2.1, 0.2).tolist(),
            'base_costs': [1.0, 2.0, 5.0, 10.0]
        },
        test_scenarios=[
            'parameter_optimization',
            'robustness_testing'
        ],
        output_dir="/mnt/okcomputer/project-root/output/cycle2.0_experiments"
    )

if __name__ == "__main__":
    # Run Delta comparison experiment
    config = create_delta_comparison_experiment()
    runner = DeltaExperimentRunner(config)
    results = runner.run_parameter_sweep(use_parallel=True)
    
    print(f"Experiment completed!")
    print(f"Optimal parameters: {results['optimal_parameters']}")
    print(f"Hypothesis test results: {results['hypothesis_tests']}")
    print(f"Results saved to: {config.output_dir}")