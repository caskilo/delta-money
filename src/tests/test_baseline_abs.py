#!/usr/bin/env python3
"""
Unit Tests for Baseline Agent-Based Simulation
Rationale: Ensure baseline simulation components work correctly and handle edge cases
Summary: Comprehensive test suite for agent behavior, monetary rules, and system integration
"""

import pytest
import numpy as np
import json
from typing import Dict, List
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulations.abs_baseline import (
    BaselineABS, HouseholdAgent, FirmAgent, BankAgent, 
    DemurrageRule, SufficiencyRule, SurplusDetectionRule,
    NetworkTopology, create_baseline_simulation
)
from models.baseline_rules import (
    ConstantMoneySupplyRule, DemurrageCurrencyRule, MutualCreditRule
)

class TestAgentBehavior:
    """Test individual agent behavior and state management"""
    
    def test_household_income_calculation(self):
        """Test household disposable income calculation"""
        household = HouseholdAgent(
            agent_id="test_household",
            wealth=50000,
            liquid_balance=10000,
            credit_exposure=20000,
            wage_rate=30000,
            labor_supply=1.0
        )
        
        disposable_income = household.calculate_disposable_income()
        
        # Expected: 30000 * 1.0 - 20000 * 0.05 - 30000 * 0.2 = 30000 - 1000 - 6000 = 23000
        expected_income = 30000 - 20000 * 0.05 - 30000 * 0.2
        assert abs(disposable_income - expected_income) < 0.01
    
    def test_household_sufficiency_status(self):
        """Test household sufficiency threshold checking"""
        # Household above threshold
        household_above = HouseholdAgent(
            agent_id="above_threshold",
            wage_rate=60000,
            sufficiency_threshold=40000
        )
        assert household_above.update_sufficiency_status() == True
        
        # Household below threshold
        household_below = HouseholdAgent(
            agent_id="below_threshold", 
            wage_rate=30000,
            sufficiency_threshold=40000
        )
        assert household_below.update_sufficiency_status() == False
    
    def test_firm_production_function(self):
        """Test firm production function"""
        firm = FirmAgent(
            agent_id="test_firm",
            capital_stock=100000,
            employment_level=10,
            productivity=1.2
        )
        
        output = firm.production_function(labor=10, capital=100000)
        
        # Cobb-Douglas: 1.2 * (100000^0.3) * (10^0.7)
        expected_output = 1.2 * (100000 ** 0.3) * (10 ** 0.7)
        assert abs(output - expected_output) < 0.01
    
    def test_firm_labor_demand(self):
        """Test firm labor demand calculation"""
        firm = FirmAgent(
            agent_id="test_firm",
            wage_rate=25000,
            employment_level=10
        )
        
        # Test different scenarios
        initial_employment = firm.employment_level
        
        # Multiple calls should give reasonable employment levels
        for _ in range(10):
            new_demand = firm.calculate_labor_demand()
            assert 1 <= new_demand <= 100  # Reasonable bounds
    
    def test_bank_credit_risk_assessment(self):
        """Test bank credit risk assessment"""
        bank = BankAgent(agent_id="test_bank")
        
        # Low-risk borrower
        low_risk = HouseholdAgent(
            agent_id="low_risk",
            wealth=200000,
            credit_exposure=10000
        )
        low_risk_rate = bank.assess_credit_risk(low_risk)
        
        # High-risk borrower
        high_risk = HouseholdAgent(
            agent_id="high_risk",
            wealth=10000,
            credit_exposure=50000
        )
        high_risk_rate = bank.assess_credit_risk(high_risk)
        
        assert high_risk_rate > low_risk_rate
        assert 0.001 <= low_risk_rate <= 0.2  # Within reasonable bounds
        assert 0.001 <= high_risk_rate <= 0.2
    
    def test_bank_lending_capacity(self):
        """Test bank lending capacity calculation"""
        bank = BankAgent(
            agent_id="test_bank",
            liquid_balance=100000,
            deposit_base=500000,
            reserve_ratio=0.1
        )
        
        capacity = bank.calculate_lending_capacity()
        
        # Expected: (100000 - 500000*0.1) * 10 = (100000 - 50000) * 10 = 500000
        expected_capacity = (100000 - 500000 * 0.1) * 10
        assert abs(capacity - expected_capacity) < 0.01

class TestMonetaryRules:
    """Test monetary rule implementations"""
    
    def test_demurrage_rule_application(self):
        """Test demurrage rule application"""
        rule = DemurrageRule(demurrage_rate=0.01)
        
        # Create mock state with agents
        agents = [
            HouseholdAgent(agent_id="agent1", liquid_balance=1000),
            HouseholdAgent(agent_id="agent2", liquid_balance=2000)
        ]
        
        state = {
            'agents': agents,
            'current_time': 30  # Monthly demurrage
        }
        
        result = rule.apply(state, {'type': 'timestep'})
        
        assert result['demurrage_applied'] == True
        assert result['amount_collected'] == 30.0  # 1% of 3000
        assert agents[0].liquid_balance == 990
        assert agents[1].liquid_balance == 1980
    
    def test_sufficiency_rule_application(self):
        """Test sufficiency rule application"""
        rule = SufficiencyRule(sufficiency_threshold=50000, redistribution_rate=0.1)
        
        agents = [
            HouseholdAgent(agent_id="rich", wealth=100000, liquid_balance=20000),
            HouseholdAgent(agent_id="poor", wealth=30000, liquid_balance=5000)
        ]
        
        state = {'agents': agents}
        
        result = rule.apply(state, {'type': 'timestep'})
        
        assert result['sufficiency_rule_applied'] == True
        assert result['amount_redistributed'] == 5000.0  # 10% of 50000 excess
        assert agents[0].liquid_balance == 15000  # 20000 - 5000
    
    def test_surplus_detection_rule(self):
        """Test surplus detection through redistribution patterns"""
        rule = SurplusDetectionRule(surplus_threshold=0.05, observation_window=30)
        
        # Create agent with high giving rate
        agent = HouseholdAgent(
            agent_id="generous",
            wealth=100000,
            redistribution_history=[1000] * 10  # Gave 1000 in each of last 10 periods
        )
        
        # Mock income calculation
        agent.calculate_disposable_income = lambda: 50000
        
        state = {'agents': [agent]}
        transaction = {
            'type': 'redistribution',
            'sender_id': 'generous',
            'amount': 1000
        }
        
        result = rule.apply(state, transaction)
        
        # Giving rate: 10000 / (50000 * 30/365) ≈ 0.243 > 0.05 threshold
        assert result['surplus_detected'] == True
        assert result['confidence'] > 0
    
    def test_constant_money_supply_rule(self):
        """Test constant money supply rule with interest"""
        rule = ConstantMoneySupplyRule(base_interest_rate=0.05)
        
        # Create lender and borrower
        lender = BankAgent(agent_id="bank", liquid_balance=100000)
        borrower = HouseholdAgent(agent_id="borrower", wealth=50000)
        
        state = {'agents': [lender, borrower]}
        transaction = {
            'type': 'loan_creation',
            'lender_id': 'bank',
            'borrower_id': 'borrower',
            'principal': 10000
        }
        
        result = rule.apply(state, transaction)
        
        assert result['rule_applied'] == True
        assert result['action'] == 'loan_created'
        assert 'interest_rate' in result
        assert borrower.credit_exposure == 10000
    
    def test_mutual_credit_rule(self):
        """Test mutual credit rule with balance caps"""
        rule = MutualCreditRule(credit_limit=10000, balance_cap=50000)
        
        sender = HouseholdAgent(agent_id="sender", liquid_balance=5000)
        receiver = HouseholdAgent(agent_id="receiver", liquid_balance=45000)
        
        state = {'agents': [sender, receiver]}
        transaction = {
            'sender_id': 'sender',
            'receiver_id': 'receiver',
            'amount': 10000,
            'type': 'payment'
        }
        
        result = rule.apply(state, transaction)
        
        # Should be rejected - would exceed receiver's balance cap
        assert result['rule_applied'] == True
        assert result['action'] == 'transaction_processed'
        assert result['receiver_balance'] == 50000  # Capped at balance_cap

class TestNetworkTopology:
    """Test network generation and analysis"""
    
    def test_small_world_network_generation(self):
        """Test small world network generation"""
        topology = NetworkTopology('small_world')
        connections = topology.generate_network(100, {'k': 4, 'p': 0.1})
        
        assert len(connections) == 100
        assert all(len(neighbors) >= 2 for neighbors in connections.values())  # Minimum connections
        
        # Check for some rewiring
        total_connections = sum(len(neighbors) for neighbors in connections.values())
        assert total_connections == 400  # 100 nodes * 4 connections each
    
    def test_network_metrics_calculation(self):
        """Test network metrics calculation"""
        topology = NetworkTopology('small_world')
        connections = topology.generate_network(50, {'k': 4, 'p': 0.1})
        
        metrics = topology.calculate_network_metrics(connections)
        
        assert 'clustering_coefficient' in metrics
        assert 'average_path_length' in metrics
        assert 'degree_distribution' in metrics
        assert 'network_density' in metrics
        
        assert 0 <= metrics['clustering_coefficient'] <= 1
        assert metrics['network_density'] > 0

class TestSimulationIntegration:
    """Test simulation integration and end-to-end functionality"""
    
    def test_simulation_initialization(self):
        """Test baseline simulation initialization"""
        sim = create_baseline_simulation(100, random_seed=12345)
        
        assert len(sim.agents) == 100
        assert sim.network is not None
        assert sim.time_step == 0
    
    def test_transaction_execution(self):
        """Test transaction execution between agents"""
        sim = create_baseline_simulation(10, random_seed=12345)
        
        # Get two agents
        agent_ids = list(sim.agents.keys())[:2]
        agent_a = sim.agents[agent_ids[0]]
        agent_b = sim.agents[agent_ids[1]]
        
        # Set initial balances
        agent_a.liquid_balance = 1000
        agent_b.liquid_balance = 500
        
        # Execute transaction
        success = sim.execute_transaction(agent_ids[0], agent_ids[1], 200, 'test')
        
        assert success == True
        assert agent_a.liquid_balance == 800
        assert agent_b.liquid_balance == 700
    
    def test_insufficient_funds_transaction(self):
        """Test transaction rejection for insufficient funds"""
        sim = create_baseline_simulation(10, random_seed=12345)
        
        agent_ids = list(sim.agents.keys())[:2]
        agent_a = sim.agents[agent_ids[0]]
        agent_b = sim.agents[agent_ids[1]]
        
        agent_a.liquid_balance = 100
        agent_b.liquid_balance = 500
        
        success = sim.execute_transaction(agent_ids[0], agent_ids[1], 200, 'test')
        
        assert success == False
        assert agent_a.liquid_balance == 100  # Unchanged
        assert agent_b.liquid_balance == 500  # Unchanged
    
    def test_monetary_rule_integration(self):
        """Test integration of monetary rules with simulation"""
        sim = create_baseline_simulation(50, random_seed=12345)
        
        # Add demurrage rule
        demurrage_rule = DemurrageRule(demurrage_rate=0.01)
        sim.add_monetary_rule(demurrage_rule)
        
        # Run for a month
        initial_metrics = sim.calculate_system_metrics()
        
        for _ in range(30):
            sim.execute_timestep()
        
        final_metrics = sim.calculate_system_metrics()
        
        # Demurrage should have been applied
        rule_metrics = demurrage_rule.get_metrics()
        assert rule_metrics['total_demurrage_collected'] > 0
    
    def test_simulation_metrics_calculation(self):
        """Test system metrics calculation"""
        sim = create_baseline_simulation(100, random_seed=12345)
        
        metrics = sim.calculate_system_metrics()
        
        required_metrics = [
            'time_step', 'total_wealth', 'total_income', 'total_employment',
            'unemployment_rate', 'gini_coefficient', 'money_supply', 'velocity', 'num_agents'
        ]
        
        for metric in required_metrics:
            assert metric in metrics
            assert isinstance(metrics[metric], (int, float))
        
        # Check reasonable bounds
        assert 0 <= metrics['gini_coefficient'] <= 1
        assert 0 <= metrics['unemployment_rate'] <= 1
        assert metrics['num_agents'] == 100
    
    def test_monte_carlo_execution(self):
        """Test Monte Carlo simulation execution"""
        sim = create_baseline_simulation(20, random_seed=12345)
        
        results = sim.run_monte_carlo(num_runs=5, duration=100)
        
        assert len(results) == 5
        assert all('run_id' in result for result in results)
        assert all('seed' in result for result in results)
        assert all('final_metrics' in result for result in results)
        
        # Results should vary due to different random seeds
        final_wealths = [result['final_metrics']['total_wealth'] for result in results]
        assert len(set(final_wealths)) > 1  # Not all identical

class TestEdgeCases:
    """Test edge cases and error conditions"""
    
    def test_empty_agent_population(self):
        """Test simulation with empty agent population"""
        sim = BaselineABS(num_agents=0)
        
        # Should handle gracefully
        metrics = sim.calculate_system_metrics()
        assert metrics['num_agents'] == 0
        assert metrics['total_wealth'] == 0
    
    def test_zero_wealth_agents(self):
        """Test agents with zero wealth"""
        sim = BaselineABS(num_agents=10)
        
        # Initialize agents with zero wealth
        for i, agent in enumerate(sim.agents.values()):
            agent.wealth = 0
            agent.liquid_balance = 0
        
        metrics = sim.calculate_system_metrics()
        assert metrics['total_wealth'] == 0
        assert metrics['gini_coefficient'] == 0  # No inequality with zero wealth
    
    def test_extreme_inequality(self):
        """Test simulation with extreme wealth inequality"""
        sim = BaselineABS(num_agents=100)
        
        # Create extreme inequality
        agents_list = list(sim.agents.values())
        for i, agent in enumerate(agents_list):
            if i < 10:  # Top 10% have 90% of wealth
                agent.wealth = 1000000
            else:
                agent.wealth = 1000
        
        metrics = sim.calculate_system_metrics()
        assert metrics['gini_coefficient'] > 0.8  # Very high inequality
    
    def test_negative_balances(self):
        """Test handling of negative balances"""
        sim = BaselineABS(num_agents=10)
        
        agent = list(sim.agents.values())[0]
        agent.liquid_balance = -1000
        
        # Should handle gracefully in metrics calculation
        metrics = sim.calculate_system_metrics()
        assert 'money_supply' in metrics
    
    def test_very_large_transactions(self):
        """Test very large transactions"""
        sim = BaselineABS(num_agents=10)
        
        agent_ids = list(sim.agents.keys())[:2]
        agent_a = sim.agents[agent_ids[0]]
        agent_b = sim.agents[agent_ids[1]]
        
        agent_a.liquid_balance = 1000000
        agent_b.liquid_balance = 1000
        
        # Large transaction
        success = sim.execute_transaction(agent_ids[0], agent_ids[1], 500000, 'large_test')
        
        assert success == True
        assert agent_a.liquid_balance == 500000
        assert agent_b.liquid_balance == 501000

class TestValidation:
    """Test validation and verification procedures"""
    
    def test_gini_coefficient_calculation(self):
        """Test Gini coefficient calculation with known values"""
        sim = BaselineABS(num_agents=100)
        
        # Perfect equality
        for agent in sim.agents.values():
            agent.wealth = 1000
        
        gini = sim._calculate_gini([a.wealth for a in sim.agents.values()])
        assert abs(gini) < 0.001  # Should be close to 0
        
        # Perfect inequality (one person has everything)
        agents_list = list(sim.agents.values())
        for i, agent in enumerate(agents_list):
            if i == 0:
                agent.wealth = 100000  # One rich person
            else:
                agent.wealth = 0  # Everyone else has nothing
        
        gini = sim._calculate_gini([a.wealth for a in sim.agents.values()])
        assert abs(gini - 1.0) < 0.001  # Should be close to 1
    
    def test_money_conservation(self):
        """Test that money is conserved in transactions"""
        sim = BaselineABS(num_agents=10)
        
        # Set initial balances
        total_initial = 0
        for agent in sim.agents.values():
            agent.liquid_balance = 1000
            total_initial += agent.liquid_balance
        
        # Execute multiple transactions
        agent_ids = list(sim.agents.keys())
        for _ in range(100):
            sender = random.choice(agent_ids)
            receiver = random.choice([a for a in agent_ids if a != sender])
            amount = random.randint(1, 100)
            
            if sim.agents[sender].liquid_balance >= amount:
                sim.execute_transaction(sender, receiver, amount, 'test')
        
        # Check conservation
        total_final = sum(agent.liquid_balance for agent in sim.agents.values())
        assert abs(total_final - total_initial) < 0.001
    
    def test_state_save_load(self):
        """Test simulation state saving and loading"""
        import tempfile
        import os
        
        sim = create_baseline_simulation(50, random_seed=12345)
        
        # Run for a few steps
        for _ in range(10):
            sim.execute_timestep()
        
        initial_metrics = sim.calculate_system_metrics()
        
        # Save state
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            temp_file = f.name
        
        try:
            sim.save_state(temp_file)
            
            # Create new simulation and load state
            new_sim = BaselineABS(50, random_seed=54321)
            new_sim.load_state(temp_file)
            
            # Verify state loaded correctly
            loaded_metrics = new_sim.calculate_system_metrics()
            
            assert loaded_metrics['total_wealth'] == initial_metrics['total_wealth']
            assert loaded_metrics['num_agents'] == initial_metrics['num_agents']
            assert new_sim.time_step == sim.time_step
            
        finally:
            os.unlink(temp_file)

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])