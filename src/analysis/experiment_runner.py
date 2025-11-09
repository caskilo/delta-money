#!/usr/bin/env python3
"""
Experiment Runner for Self-Balancing Monetary Model Investigation
Rationale: Automated experiment execution with comprehensive data collection and analysis
Summary: Monte Carlo simulation runner with parameter sweeps, scenario testing, and results aggregation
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

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add parent directory to path for imports
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.simulations.abs_baseline import BaselineABS, create_baseline_simulation
from src.models.baseline_rules import (
    MonetaryRuleInterface, ConstantMoneySupplyRule, 
    DemurrageCurrencyRule, MutualCreditRule, create_comparison_suite
)

@dataclass
class ExperimentConfig:
    """Configuration for simulation experiments"""
    name: str
    description: str
    num_runs: int
    duration: int
    num_agents: int
    agent_types: Dict[str, float]
    network_type: str
    network_params: Dict[str, Any]
    monetary_rules: List[Dict[str, Any]]
    scenarios: Optional[List[Dict[str, Any]]] = None
    random_seed_base: int = 12345
    metrics_frequency: int = 10
    save_raw_data: bool = True
    output_dir: str = "experiment_results"

class ExperimentRunner:
    """Main experiment execution engine"""
    
    def __init__(self, config: ExperimentConfig):
        self.config = config
        self.results = []
        self.start_time = None
        self.experiment_id = self._generate_experiment_id()
        
        # Create output directory
        Path(config.output_dir).mkdir(exist_ok=True)
        
        logger.info(f"Initialized experiment runner for: {config.name}")
        logger.info(f"Experiment ID: {self.experiment_id}")
    
    def _generate_experiment_id(self) -> str:
        """Generate unique experiment identifier"""
        config_str = json.dumps(self.config.__dict__, sort_keys=True)
        return hashlib.md5(config_str.encode()).hexdigest()[:12]
    
    def run_single_simulation(self, run_id: int, scenario: Optional[Dict] = None) -> Dict[str, Any]:
        """Run a single simulation with given parameters"""
        try:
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
            
            # Add monetary rules
            for rule_config in self.config.monetary_rules:
                rule = self._create_monetary_rule(rule_config)
                sim.add_monetary_rule(rule)
            
            # Run simulation
            result = sim.run_simulation(
                duration=self.config.duration,
                scenario=scenario
            )
            
            # Add metadata
            result['run_id'] = run_id
            result['seed'] = self.config.random_seed_base + run_id
            result['scenario'] = scenario['name'] if scenario else 'baseline'
            result['timestamp'] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            logger.error(f"Error in simulation run {run_id}: {str(e)}")
            return {
                'run_id': run_id,
                'error': str(e),
                'success': False
            }
    
    def _create_monetary_rule(self, rule_config: Dict[str, Any]) -> MonetaryRuleInterface:
        """Create monetary rule from configuration"""
        rule_type = rule_config['type']
        params = rule_config.get('params', {})
        
        if rule_type == 'demurrage':
            return DemurrageCurrencyRule(**params)
        elif rule_type == 'constant_supply':
            return ConstantMoneySupplyRule(**params)
        elif rule_type == 'mutual_credit':
            return MutualCreditRule(**params)
        else:
            raise ValueError(f"Unknown rule type: {rule_type}")
    
    def run_experiment(self, use_parallel: bool = True) -> Dict[str, Any]:
        """Run complete experiment with all configurations"""
        self.start_time = time.time()
        logger.info(f"Starting experiment: {self.config.name}")
        
        all_results = []
        
        # Run baseline scenarios
        baseline_results = self._run_scenario_group(
            scenario_name="baseline",
            scenario_config=None,
            use_parallel=use_parallel
        )
        all_results.extend(baseline_results)
        
        # Run additional scenarios if specified
        if self.config.scenarios:
            for scenario_config in self.config.scenarios:
                scenario_results = self._run_scenario_group(
                    scenario_name=scenario_config['name'],
                    scenario_config=scenario_config,
                    use_parallel=use_parallel
                )
                all_results.extend(scenario_results)
        
        # Process and save results
        self.results = all_results
        processed_results = self._process_results()
        self._save_results(processed_results)
        
        elapsed_time = time.time() - self.start_time
        logger.info(f"Experiment completed in {elapsed_time:.2f} seconds")
        
        return processed_results
    
    def _run_scenario_group(self, scenario_name: str, scenario_config: Optional[Dict], 
                          use_parallel: bool = True) -> List[Dict[str, Any]]:
        """Run simulations for a specific scenario group"""
        logger.info(f"Running scenario group: {scenario_name}")
        
        run_ids = list(range(self.config.num_runs))
        scenarios = [scenario_config] * len(run_ids) if scenario_config else [None] * len(run_ids)
        
        if use_parallel and len(run_ids) > 1:
            # Parallel execution
            with mp.Pool() as pool:
                results = pool.starmap(
                    self.run_single_simulation,
                    zip(run_ids, scenarios)
                )
        else:
            # Sequential execution
            results = []
            for run_id, scenario in zip(run_ids, scenarios):
                result = self.run_single_simulation(run_id, scenario)
                results.append(result)
        
        # Add scenario metadata
        for result in results:
            result['scenario_group'] = scenario_name
        
        return results
    
    def _process_results(self) -> Dict[str, Any]:
        """Process and aggregate simulation results"""
        logger.info("Processing experiment results...")
        
        # Filter out failed runs
        successful_runs = [r for r in self.results if r.get('success', True) and 'error' not in r]
        failed_runs = [r for r in self.results if not r.get('success', True) or 'error' in r]
        
        logger.info(f"Successful runs: {len(successful_runs)}")
        logger.info(f"Failed runs: {len(failed_runs)}")
        
        if not successful_runs:
            return {
                'experiment_id': self.experiment_id,
                'config': self.config.__dict__,
                'success': False,
                'error': 'No successful simulation runs'
            }
        
        # Aggregate metrics
        summary_stats = self._calculate_summary_statistics(successful_runs)
        
        # Create time series data
        time_series_data = self._create_time_series_data(successful_runs)
        
        # Analyze monetary rule performance
        rule_analysis = self._analyze_monetary_rules(successful_runs)
        
        # Hypothesis testing results
        hypothesis_results = self._test_hypotheses(successful_runs)
        
        processed_results = {
            'experiment_id': self.experiment_id,
            'config': self.config.__dict__,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_runs': len(self.results),
                'successful_runs': len(successful_runs),
                'failed_runs': len(failed_runs),
                'failure_rate': len(failed_runs) / len(self.results) if self.results else 0
            },
            'summary_statistics': summary_stats,
            'time_series': time_series_data,
            'monetary_rule_analysis': rule_analysis,
            'hypothesis_tests': hypothesis_results,
            'failed_runs': failed_runs
        }
        
        return processed_results
    
    def _calculate_summary_statistics(self, results: List[Dict]) -> Dict[str, Any]:
        """Calculate summary statistics across all runs"""
        # Collect final metrics from all runs
        final_metrics = []
        for result in results:
            if 'final_metrics' in result and result['final_metrics']:
                final_metrics.append(result['final_metrics'])
        
        if not final_metrics:
            return {}
        
        # Calculate statistics for each metric
        stats = {}
        metric_names = final_metrics[0].keys()
        
        for metric in metric_names:
            values = [fm[metric] for fm in final_metrics if metric in fm]
            if values:
                stats[metric] = {
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values),
                    'median': np.median(values),
                    'q25': np.percentile(values, 25),
                    'q75': np.percentile(values, 75)
                }
        
        return stats
    
    def _create_time_series_data(self, results: List[Dict]) -> Dict[str, Any]:
        """Create aggregated time series data"""
        # Collect all time series
        all_time_series = []
        for result in results:
            if 'time_series' in result:
                all_time_series.extend(result['time_series'])
        
        if not all_time_series:
            return {}
        
        # Group by time step and calculate statistics
        time_steps = sorted(set(ts['time'] for ts in all_time_series))
        
        time_series_stats = {}
        for time_step in time_steps:
            step_data = [ts['metrics'] for ts in all_time_series if ts['time'] == time_step]
            
            if step_data:
                time_series_stats[time_step] = {}
                metric_names = step_data[0].keys()
                
                for metric in metric_names:
                    values = [sd[metric] for sd in step_data if metric in sd]
                    if values:
                        time_series_stats[time_step][metric] = {
                            'mean': np.mean(values),
                            'std': np.std(values),
                            'min': np.min(values),
                            'max': np.max(values)
                        }
        
        return time_series_stats
    
    def _analyze_monetary_rules(self, results: List[Dict]) -> Dict[str, Any]:
        """Analyze monetary rule performance across runs"""
        rule_analysis = {}
        
        for result in results:
            if 'monetary_rule_metrics' in result:
                for rule_name, metrics in result['monetary_rule_metrics'].items():
                    if rule_name not in rule_analysis:
                        rule_analysis[rule_name] = {}
                    
                    for metric, value in metrics.items():
                        if metric not in rule_analysis[rule_name]:
                            rule_analysis[rule_name][metric] = []
                        rule_analysis[rule_name][metric].append(value)
        
        # Calculate statistics for each rule metric
        rule_stats = {}
        for rule_name, metrics in rule_analysis.items():
            rule_stats[rule_name] = {}
            for metric, values in metrics.items():
                if values:
                    rule_stats[rule_name][metric] = {
                        'mean': np.mean(values),
                        'std': np.std(values),
                        'min': np.min(values),
                        'max': np.max(values)
                    }
        
        return rule_stats
    
    def _test_hypotheses(self, results: List[Dict]) -> Dict[str, Any]:
        """Test research hypotheses using simulation results"""
        hypothesis_results = {}
        
        # Test H1: Redistribution-Surplus Correlation
        hypothesis_results['H1_redistribution_surplus'] = self._test_redistribution_surplus_correlation(results)
        
        # Test H2: Sufficiency reduces wealth accumulation
        hypothesis_results['H2_sufficiency_constraint'] = self._test_sufficiency_effects(results)
        
        # Test H3: Self-balancing improves stability
        hypothesis_results['H3_stability_improvement'] = self._test_stability_improvement(results)
        
        return hypothesis_results
    
    def _test_redistribution_surplus_correlation(self, results: List[Dict]) -> Dict[str, Any]:
        """Test correlation between redistribution and economic surplus"""
        correlations = []
        
        for result in results:
            if 'time_series' in result:
                time_series = result['time_series']
                
                # Extract redistribution rates and surplus indicators
                redistribution_rates = []
                surplus_indicators = []
                
                for ts in time_series:
                    metrics = ts['metrics']
                    if 'redistribution_rate' in metrics and 'surplus_indicators' in metrics:
                        redistribution_rates.append(metrics['redistribution_rate'])
                        surplus_indicators.append(metrics['surplus_indicators'])
                
                if len(redistribution_rates) > 10:  # Need sufficient data
                    correlation = np.corrcoef(redistribution_rates, surplus_indicators)[0, 1]
                    if not np.isnan(correlation):
                        correlations.append(correlation)
        
        if correlations:
            return {
                'hypothesis': 'H1: Redistribution correlates with surplus',
                'test_statistic': 'Pearson correlation',
                'correlations': correlations,
                'mean_correlation': np.mean(correlations),
                'std_correlation': np.std(correlations),
                'significant_positive': sum(1 for c in correlations if c > 0.3) / len(correlations),
                'success': np.mean(correlations) > 0.3
            }
        
        return {'hypothesis': 'H1', 'error': 'Insufficient data'}
    
    def _test_sufficiency_effects(self, results: List[Dict]) -> Dict[str, Any]:
        """Test if sufficiency thresholds reduce wealth accumulation"""
        # Compare runs with and without sufficiency rules
        sufficiency_runs = []
        baseline_runs = []
        
        for result in results:
            has_sufficiency = any('sufficiency' in rule.get('type', '') 
                                for rule in self.config.monetary_rules)
            
            if 'final_metrics' in result:
                gini = result['final_metrics'].get('gini_coefficient')
                if gini is not None:
                    if has_sufficiency:
                        sufficiency_runs.append(gini)
                    else:
                        baseline_runs.append(gini)
        
        if sufficiency_runs and baseline_runs:
            from scipy import stats
            
            # T-test comparing inequality levels
            t_stat, p_value = stats.ttest_ind(sufficiency_runs, baseline_runs)
            
            return {
                'hypothesis': 'H2: Sufficiency reduces inequality',
                'test_statistic': 'Independent t-test',
                'baseline_mean': np.mean(baseline_runs),
                'sufficiency_mean': np.mean(sufficiency_runs),
                't_statistic': t_stat,
                'p_value': p_value,
                'success': np.mean(sufficiency_runs) < np.mean(baseline_runs) and p_value < 0.05
            }
        
        return {'hypothesis': 'H2', 'error': 'Insufficient comparison data'}
    
    def _test_stability_improvement(self, results: List[Dict]) -> Dict[str, Any]:
        """Test if self-balancing systems show improved stability"""
        stabilities = []
        
        for result in results:
            if 'time_series' in result:
                time_series = result['time_series']
                
                # Calculate volatility metrics
                gini_values = [ts['metrics'].get('gini_coefficient') for ts in time_series]
                gini_values = [g for g in gini_values if g is not None]
                
                if len(gini_values) > 20:
                    volatility = np.std(gini_values) / np.mean(gini_values)
                    stabilities.append(volatility)
        
        if stabilities:
            return {
                'hypothesis': 'H3: Self-balancing improves stability',
                'test_statistic': 'Coefficient of variation',
                'volatilities': stabilities,
                'mean_volatility': np.mean(stabilities),
                'std_volatility': np.std(stabilities),
                'success': np.mean(stabilities) < 0.1  # Low volatility threshold
            }
        
        return {'hypothesis': 'H3', 'error': 'Insufficient stability data'}
    
    def _save_results(self, results: Dict[str, Any]) -> None:
        """Save experiment results to files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{self.config.output_dir}/experiment_{self.experiment_id}_{timestamp}"
        
        # Save main results
        with open(f"{base_filename}_results.json", 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save raw time series data as CSV
        if 'time_series' in results and results['time_series']:
            time_series_df = self._time_series_to_dataframe(results['time_series'])
            time_series_df.to_csv(f"{base_filename}_timeseries.csv", index=False)
        
        # Save summary statistics
        if 'summary_statistics' in results:
            summary_df = self._summary_to_dataframe(results['summary_statistics'])
            summary_df.to_csv(f"{base_filename}_summary.csv")
        
        # Save configuration
        with open(f"{base_filename}_config.json", 'w') as f:
            json.dump(self.config.__dict__, f, indent=2)
        
        logger.info(f"Results saved to {base_filename}*")
    
    def _time_series_to_dataframe(self, time_series: Dict[str, Any]) -> pd.DataFrame:
        """Convert time series data to DataFrame"""
        rows = []
        for time_step, metrics in time_series.items():
            for metric, stats in metrics.items():
                row = {
                    'time_step': time_step,
                    'metric': metric,
                    **stats
                }
                rows.append(row)
        
        return pd.DataFrame(rows)
    
    def _summary_to_dataframe(self, summary_stats: Dict[str, Any]) -> pd.DataFrame:
        """Convert summary statistics to DataFrame"""
        rows = []
        for metric, stats in summary_stats.items():
            for stat_name, value in stats.items():
                rows.append({
                    'metric': metric,
                    'statistic': stat_name,
                    'value': value
                })
        
        return pd.DataFrame(rows).pivot(index='metric', columns='statistic', values='value')

def create_baseline_comparison_experiment() -> ExperimentConfig:
    """Create baseline comparison experiment configuration"""
    
    return ExperimentConfig(
        name="Baseline Monetary System Comparison",
        description="Compare constant money supply, demurrage currency, and mutual credit systems",
        num_runs=50,
        duration=365,
        num_agents=1000,
        agent_types={
            'household': 0.7,
            'firm': 0.2,
            'bank': 0.1
        },
        network_type='small_world',
        network_params={'k': 4, 'p': 0.1},
        monetary_rules=[
            {
                'type': 'constant_supply',
                'params': {
                    'money_supply': 10000000,
                    'base_interest_rate': 0.05,
                    'inflation_target': 0.02
                }
            }
        ],
        scenarios=[
            {
                'name': 'economic_shock',
                'type': 'demand_shock',
                'start_time': 180,
                'end_time': 240,
                'magnitude': -0.2
            }
        ],
        output_dir="/mnt/okcomputer/project-root/output/experiments"
    )

def create_demurrage_study_experiment() -> ExperimentConfig:
    """Create demurrage currency study experiment"""
    
    return ExperimentConfig(
        name="Demurrage Currency Parameter Study",
        description="Study effects of different demurrage rates on economic dynamics",
        num_runs=30,
        duration=730,
        num_agents=500,
        agent_types={
            'household': 0.8,
            'firm': 0.15,
            'bank': 0.05
        },
        network_type='scale_free',
        network_params={'alpha': 2.1},
        monetary_rules=[
            {
                'type': 'demurrage',
                'params': {
                    'demurrage_rate': 0.01,
                    'frequency': 'monthly'
                }
            }
        ],
        output_dir="/mnt/okcomputer/project-root/output/experiments"
    )

def create_comprehensive_study() -> List[ExperimentConfig]:
    """Create comprehensive study with multiple experiments"""
    
    experiments = []
    
    # Baseline comparison
    experiments.append(create_baseline_comparison_experiment())
    
    # Demurrage parameter sweep
    for rate in [0.005, 0.01, 0.02, 0.05]:
        config = create_demurrage_study_experiment()
        config.name = f"Demurrage Study - Rate {rate}"
        config.monetary_rules[0]['params']['demurrage_rate'] = rate
        experiments.append(config)
    
    # Mutual credit variations
    for credit_limit in [5000, 10000, 20000]:
        config = create_baseline_comparison_experiment()
        config.name = f"Mutual Credit Study - Limit {credit_limit}"
        config.monetary_rules = [
            {
                'type': 'mutual_credit',
                'params': {
                    'credit_limit': credit_limit,
                    'balance_cap': credit_limit * 5,
                    'transaction_fee': 0.001
                }
            }
        ]
        experiments.append(config)
    
    return experiments

if __name__ == "__main__":
    # Run baseline comparison experiment
    config = create_baseline_comparison_experiment()
    runner = ExperimentRunner(config)
    results = runner.run_experiment(use_parallel=True)
    
    print(f"Experiment completed: {results['summary']}")
    print(f"Results saved to: {config.output_dir}")