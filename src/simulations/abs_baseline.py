#!/usr/bin/env python3
"""
Baseline Agent-Based Simulation for Self-Balancing Monetary Models
Rationale: Implement baseline simulation framework with modular monetary rule interfaces
Summary: Core ABS implementation with agent types, interaction rules, and monetary policy interfaces
"""

import numpy as np
import pandas as pd
import networkx as nx
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import random
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AgentState:
    """Base state class for all agents"""
    agent_id: str
    wealth: float = 0.0
    liquid_balance: float = 0.0
    credit_exposure: float = 0.0
    sufficiency_threshold: float = 50000.0  # Annual basic needs
    propensity_to_redistribute: float = 0.1  # Probability of giving
    risk_preference: float = 0.5  # 0-1 scale

@dataclass
class HouseholdAgent(AgentState):
    """Household agent with consumption and labor decisions"""
    consumption_target: float = 30000.0
    labor_supply: float = 1.0  # Full-time equivalent
    wage_rate: float = 25000.0  # Annual wage
    unemployment_duration: int = 0
    job_search_intensity: float = 0.5
    
    def calculate_disposable_income(self) -> float:
        """Calculate disposable income after taxes and debt service"""
        gross_income = self.wage_rate * self.labor_supply
        debt_service = self.credit_exposure * 0.05  # 5% interest rate
        taxes = gross_income * 0.2  # 20% tax rate
        return gross_income - debt_service - taxes
    
    def update_sufficiency_status(self) -> bool:
        """Check if household meets sufficiency threshold"""
        disposable_income = self.calculate_disposable_income()
        return disposable_income >= self.sufficiency_threshold

@dataclass
class FirmAgent(AgentState):
    """Firm agent with production and employment decisions"""
    capital_stock: float = 100000.0
    employment_level: int = 10
    wage_rate: float = 25000.0
    productivity: float = 1.0
    market_share: float = 0.01
    
    def production_function(self, labor: float, capital: float) -> float:
        """Cobb-Douglas production function"""
        alpha = 0.3  # Capital share
        return self.productivity * (capital ** alpha) * (labor ** (1 - alpha))
    
    def calculate_labor_demand(self) -> int:
        """Calculate optimal labor demand based on wages and productivity"""
        # Simplified labor demand calculation
        marginal_product_labor = self.productivity * 0.7  # Labor share
        if marginal_product_labor > self.wage_rate / 1000:  # Scale factor
            return self.employment_level + 1
        elif marginal_product_labor < self.wage_rate / 1200:
            return max(1, self.employment_level - 1)
        return self.employment_level

@dataclass
class BankAgent(AgentState):
    """Bank agent with lending and risk management"""
    loan_portfolio: List[Dict] = field(default_factory=list)
    deposit_base: float = 1000000.0
    reserve_ratio: float = 0.1
    interest_rate: float = 0.05
    default_rate: float = 0.02
    
    def assess_credit_risk(self, borrower: AgentState) -> float:
        """Assess credit risk for potential borrower"""
        base_rate = self.interest_rate
        
        # Risk factors
        wealth_factor = min(1.0, borrower.wealth / 100000)
        debt_factor = max(1.0, 1 + borrower.credit_exposure / borrower.wealth if borrower.wealth > 0 else 2.0)
        
        risk_adjusted_rate = base_rate * debt_factor / wealth_factor
        return min(0.2, risk_adjusted_rate)  # Cap at 20%
    
    def calculate_lending_capacity(self) -> float:
        """Calculate available lending capacity based on reserves"""
        required_reserves = self.deposit_base * self.reserve_ratio
        excess_reserves = self.liquid_balance - required_reserves
        return max(0, excess_reserves * 10)  # 10:1 leverage ratio

@dataclass
class CentralLedgerAgent(AgentState):
    """Central ledger managing monetary policy"""
    total_money_supply: float = 10000000.0
    demurrage_rate: float = 0.0
    redistribution_pool: float = 0.0
    surplus_indicators: Dict[str, bool] = field(default_factory=dict)
    policy_active: bool = False
    
    def apply_demurrage(self, agents: List[AgentState]) -> float:
        """Apply demurrage to money holdings"""
        if self.demurrage_rate <= 0:
            return 0.0
        
        total_collected = 0.0
        for agent in agents:
            if hasattr(agent, 'liquid_balance'):
                demurrage_amount = agent.liquid_balance * self.demurrage_rate
                agent.liquid_balance -= demurrage_amount
                total_collected += demurrage_amount
        
        self.redistribution_pool += total_collected
        return total_collected
    
    def detect_surplus(self, agents: List[AgentState], window: int = 30) -> Dict[str, float]:
        """Detect economic surplus through redistribution patterns"""
        surplus_metrics = {}
        
        for agent in agents:
            if hasattr(agent, 'redistribution_history'):
                recent_giving = sum(agent.redistribution_history[-window:])
                total_income = agent.calculate_disposable_income() if hasattr(agent, 'calculate_disposable_income') else 0
                
                if total_income > 0:
                    giving_rate = recent_giving / (total_income * window / 365)
                    surplus_metrics[agent.agent_id] = giving_rate
        
        return surplus_metrics

class MonetaryRuleInterface(ABC):
    """Abstract interface for monetary policy rules"""
    
    @abstractmethod
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply monetary rule to transaction"""
        pass
    
    @abstractmethod
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update rule parameters based on system state"""
        pass
    
    @abstractmethod
    def get_metrics(self) -> Dict[str, float]:
        """Return relevant metrics for this rule"""
        pass

class DemurrageRule(MonetaryRuleInterface):
    """Silvio Gesell's demurrage currency implementation"""
    
    def __init__(self, demurrage_rate: float = 0.01, frequency: str = 'monthly'):
        self.demurrage_rate = demurrage_rate
        self.frequency = frequency
        self.total_collected = 0.0
        self.application_count = 0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply demurrage to money holdings"""
        current_time = state.get('current_time', 0)
        
        # Check if it's time to apply demurrage
        if self.frequency == 'monthly' and current_time % 30 == 0:
            agents = state.get('agents', [])
            total_demurrage = 0.0
            
            for agent in agents:
                if hasattr(agent, 'liquid_balance'):
                    demurrage_amount = agent.liquid_balance * self.demurrage_rate
                    agent.liquid_balance -= demurrage_amount
                    total_demurrage += demurrage_amount
            
            self.total_collected += total_demurrage
            self.application_count += 1
            
            return {
                'demurrage_applied': True,
                'amount_collected': total_demurrage,
                'affected_agents': len(agents)
            }
        
        return {'demurrage_applied': False}
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Adjust demurrage rate based on system velocity"""
        target_velocity = system_metrics.get('target_velocity', 2.0)
        current_velocity = system_metrics.get('current_velocity', 1.0)
        
        if current_velocity < target_velocity:
            self.demurrage_rate *= 1.1  # Increase to encourage spending
        else:
            self.demurrage_rate *= 0.9  # Decrease to reduce pressure
        
        # Keep within reasonable bounds
        self.demurrage_rate = max(0.001, min(0.05, self.demurrage_rate))
    
    def get_metrics(self) -> Dict[str, float]:
        """Return demurrage-specific metrics"""
        return {
            'total_demurrage_collected': self.total_collected,
            'demurrage_applications': self.application_count,
            'current_rate': self.demurrage_rate,
            'average_collection': self.total_collected / max(1, self.application_count)
        }

class SufficiencyRule(MonetaryRuleInterface):
    """Individual sufficiency threshold implementation"""
    
    def __init__(self, sufficiency_threshold: float = 50000.0, redistribution_rate: float = 0.1):
        self.sufficiency_threshold = sufficiency_threshold
        self.redistribution_rate = redistribution_rate
        self.total_redistributed = 0.0
        self.affected_agents = 0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply sufficiency-based redistribution"""
        agents = state.get('agents', [])
        total_redistributed = 0.0
        affected_count = 0
        
        for agent in agents:
            if hasattr(agent, 'wealth') and agent.wealth > self.sufficiency_threshold:
                excess_wealth = agent.wealth - self.sufficiency_threshold
                redistribution_amount = excess_wealth * self.redistribution_rate
                
                if hasattr(agent, 'liquid_balance'):
                    agent.liquid_balance -= redistribution_amount
                    total_redistributed += redistribution_amount
                    affected_count += 1
        
        self.total_redistributed += total_redistributed
        self.affected_agents += affected_count
        
        return {
            'sufficiency_rule_applied': True,
            'amount_redistributed': total_redistributed,
            'affected_agents': affected_count
        }
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Adjust sufficiency threshold based on cost of living"""
        inflation_rate = system_metrics.get('inflation_rate', 0.0)
        self.sufficiency_threshold *= (1 + inflation_rate)
        
        # Adjust redistribution rate based on inequality
        gini_coefficient = system_metrics.get('gini_coefficient', 0.3)
        if gini_coefficient > 0.4:  # High inequality
            self.redistribution_rate *= 1.05
        else:
            self.redistribution_rate *= 0.95
        
        # Keep within bounds
        self.redistribution_rate = max(0.05, min(0.3, self.redistribution_rate))
    
    def get_metrics(self) -> Dict[str, float]:
        """Return sufficiency rule metrics"""
        return {
            'total_redistributed': self.total_redistributed,
            'affected_agents': self.affected_agents,
            'current_threshold': self.sufficiency_threshold,
            'current_rate': self.redistribution_rate
        }

class SurplusDetectionRule(MonetaryRuleInterface):
    """Voluntary redistribution as surplus indicator"""
    
    def __init__(self, observation_window: int = 30, surplus_threshold: float = 0.05):
        self.observation_window = observation_window
        self.surplus_threshold = surplus_threshold
        self.surplus_detections = 0
        self.false_positives = 0
        self.confidence_scores = []
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Detect economic surplus through redistribution patterns"""
        if transaction.get('type') != 'redistribution':
            return {'surplus_detected': False}
        
        donor_id = transaction.get('sender_id')
        agents = {agent.agent_id: agent for agent in state.get('agents', [])}
        
        if donor_id not in agents:
            return {'surplus_detected': False}
        
        donor = agents[donor_id]
        
        # Calculate recent redistribution rate
        if hasattr(donor, 'redistribution_history'):
            recent_giving = sum(donor.redistribution_history[-self.observation_window:])
            total_income = donor.calculate_disposable_income() if hasattr(donor, 'calculate_disposable_income') else 0
            
            if total_income > 0:
                giving_rate = recent_giving / (total_income * self.observation_window / 365)
                
                if giving_rate > self.surplus_threshold:
                    # Surplus detected - trigger expansionary policy
                    if 'money_supply' in state:
                        state['money_supply'] *= 1.01
                    
                    self.surplus_detections += 1
                    confidence = min(1.0, giving_rate / self.surplus_threshold - 1)
                    self.confidence_scores.append(confidence)
                    
                    return {
                        'surplus_detected': True,
                        'donor_id': donor_id,
                        'giving_rate': giving_rate,
                        'confidence': confidence
                    }
        
        return {'surplus_detected': False}
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Adjust surplus threshold based on system-wide patterns"""
        avg_redistribution_rate = system_metrics.get('avg_redistribution_rate', 0.02)
        self.surplus_threshold = avg_redistribution_rate * 1.5
        
        # Update observation window based on data availability
        data_quality = system_metrics.get('data_quality', 0.8)
        if data_quality > 0.9:
            self.observation_window = max(7, self.observation_window - 1)
        elif data_quality < 0.6:
            self.observation_window = min(90, self.observation_window + 5)
    
    def get_metrics(self) -> Dict[str, float]:
        """Return surplus detection metrics"""
        return {
            'surplus_detections': self.surplus_detections,
            'false_positives': self.false_positives,
            'average_confidence': np.mean(self.confidence_scores) if self.confidence_scores else 0,
            'current_threshold': self.surplus_threshold,
            'observation_window': self.observation_window
        }

class NetworkTopology:
    """Manages agent connection patterns and network dynamics"""
    
    def __init__(self, topology_type: str = 'small_world'):
        self.topology_type = topology_type
        self.connection_matrix = {}
        self.clustering_coefficient = 0.0
        self.average_path_length = 0.0
    
    def generate_network(self, num_agents: int, connection_params: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate network topology"""
        if self.topology_type == 'random':
            return self._generate_random_network(num_agents, connection_params)
        elif self.topology_type == 'small_world':
            return self._generate_small_world_network(num_agents, connection_params)
        elif self.topology_type == 'scale_free':
            return self._generate_scale_free_network(num_agents, connection_params)
        else:
            raise ValueError(f"Unknown topology type: {self.topology_type}")
    
    def _generate_small_world_network(self, num_agents: int, params: Dict[str, Any]) -> Dict[str, List[str]]:
        """Generate Watts-Strogatz small world network"""
        k = params.get('k', 4)  # Initial connections per node
        p = params.get('p', 0.1)  # Rewiring probability
        
        # Create ring lattice
        connections = {str(i): [] for i in range(num_agents)}
        
        for i in range(num_agents):
            for j in range(1, k//2 + 1):
                connections[str(i)].append(str((i + j) % num_agents))
                connections[str(i)].append(str((i - j) % num_agents))
        
        # Rewire edges
        for i in range(num_agents):
            for j in range(len(connections[str(i)])):
                if random.random() < p:
                    # Rewire this connection
                    new_target = str(random.randint(0, num_agents - 1))
                    while new_target == str(i) or new_target in connections[str(i)]:
                        new_target = str(random.randint(0, num_agents - 1))
                    connections[str(i)][j] = new_target
        
        return connections
    
    def calculate_network_metrics(self, connections: Dict[str, List[str]]) -> Dict[str, float]:
        """Calculate key network metrics"""
        # Convert to NetworkX graph for analysis
        G = nx.Graph()
        for node, neighbors in connections.items():
            for neighbor in neighbors:
                G.add_edge(node, neighbor)
        
        metrics = {
            'clustering_coefficient': nx.average_clustering(G),
            'average_path_length': nx.average_shortest_path_length(G) if nx.is_connected(G) else float('inf'),
            'degree_distribution': [G.degree(node) for node in G.nodes()],
            'network_density': nx.density(G)
        }
        
        return metrics

class BaselineABS:
    """Baseline Agent-Based Simulation for monetary systems"""
    
    def __init__(self, num_agents: int = 1000, random_seed: int = 42):
        self.num_agents = num_agents
        self.random_seed = random_seed
        random.seed(random_seed)
        np.random.seed(random_seed)
        
        self.agents = {}
        self.network = None
        self.monetary_rules = []
        self.time_step = 0
        self.history = []
        
        logger.info(f"Initialized Baseline ABS with {num_agents} agents, seed={random_seed}")
    
    def initialize_population(self, agent_types: Dict[str, float]) -> None:
        """Initialize agent population with specified type distribution"""
        agent_counter = 0
        
        for agent_type, proportion in agent_types.items():
            num_type = int(self.num_agents * proportion)
            
            for _ in range(num_type):
                agent_id = f"{agent_type}_{agent_counter}"
                
                if agent_type == 'household':
                    agent = HouseholdAgent(
                        agent_id=agent_id,
                        wealth=np.random.lognormal(10, 1),
                        liquid_balance=np.random.lognormal(8, 0.5),
                        wage_rate=np.random.normal(25000, 5000)
                    )
                elif agent_type == 'firm':
                    agent = FirmAgent(
                        agent_id=agent_id,
                        wealth=np.random.lognormal(12, 1.5),
                        liquid_balance=np.random.lognormal(10, 1),
                        employment_level=np.random.randint(5, 50)
                    )
                elif agent_type == 'bank':
                    agent = BankAgent(
                        agent_id=agent_id,
                        wealth=np.random.lognormal(14, 2),
                        liquid_balance=np.random.lognormal(12, 1.5)
                    )
                else:
                    agent = AgentState(agent_id=agent_id)
                
                self.agents[agent_id] = agent
                agent_counter += 1
        
        logger.info(f"Initialized {len(self.agents)} agents of types: {list(agent_types.keys())}")
    
    def configure_network(self, topology_type: str = 'small_world', **kwargs) -> None:
        """Configure agent network topology"""
        network_gen = NetworkTopology(topology_type)
        self.network = network_gen.generate_network(len(self.agents), kwargs)
        logger.info(f"Configured {topology_type} network with {len(self.network)} nodes")
    
    def add_monetary_rule(self, rule: MonetaryRuleInterface) -> None:
        """Add monetary policy rule to simulation"""
        self.monetary_rules.append(rule)
        logger.info(f"Added monetary rule: {type(rule).__name__}")
    
    def execute_transaction(self, agent_a_id: str, agent_b_id: str, amount: float, transaction_type: str) -> bool:
        """Execute transaction between two agents"""
        if agent_a_id not in self.agents or agent_b_id not in self.agents:
            return False
        
        agent_a = self.agents[agent_a_id]
        agent_b = self.agents[agent_b_id]
        
        # Check if agent A has sufficient funds
        if hasattr(agent_a, 'liquid_balance') and agent_a.liquid_balance < amount:
            return False
        
        # Execute transaction
        if hasattr(agent_a, 'liquid_balance') and hasattr(agent_b, 'liquid_balance'):
            agent_a.liquid_balance -= amount
            agent_b.liquid_balance += amount
        
        # Update wealth
        if hasattr(agent_a, 'wealth') and hasattr(agent_b, 'wealth'):
            agent_a.wealth -= amount
            agent_b.wealth += amount
        
        # Apply monetary rules
        transaction_data = {
            'sender_id': agent_a_id,
            'receiver_id': agent_b_id,
            'amount': amount,
            'type': transaction_type,
            'timestamp': self.time_step
        }
        
        state_data = {
            'agents': list(self.agents.values()),
            'current_time': self.time_step,
            'money_supply': sum(agent.liquid_balance for agent in self.agents.values() 
                              if hasattr(agent, 'liquid_balance'))
        }
        
        for rule in self.monetary_rules:
            rule.apply(state_data, transaction_data)
        
        return True
    
    def step_household_decisions(self) -> None:
        """Update household agent decisions"""
        for agent in self.agents.values():
            if isinstance(agent, HouseholdAgent):
                # Update employment status
                if agent.unemployment_duration > 0:
                    agent.unemployment_duration -= 1
                    # Job search
                    if random.random() < agent.job_search_intensity * 0.1:
                        agent.unemployment_duration = 0
                        agent.labor_supply = 1.0
                
                # Update sufficiency status
                if agent.update_sufficiency_status():
                    # Above sufficiency - may redistribute
                    if random.random() < agent.propensity_to_redistribute:
                        self._execute_redistribution(agent)
    
    def step_firm_decisions(self) -> None:
        """Update firm agent decisions"""
        for agent in self.agents.values():
            if isinstance(agent, FirmAgent):
                # Update employment based on demand
                optimal_employment = agent.calculate_labor_demand()
                agent.employment_level = max(1, optimal_employment)
                
                # Pay wages
                total_wages = agent.employment_level * agent.wage_rate
                if agent.liquid_balance >= total_wages:
                    agent.liquid_balance -= total_wages
                    
                    # Distribute wages to employed households
                    employed_households = [a for a in self.agents.values() 
                                         if isinstance(a, HouseholdAgent) and a.unemployment_duration == 0]
                    
                    for household in employed_households[:agent.employment_level]:
                        household.liquid_balance += agent.wage_rate
    
    def step_bank_decisions(self) -> None:
        """Update bank agent decisions"""
        for agent in self.agents.values():
            if isinstance(agent, BankAgent):
                # Process loan applications
                lending_capacity = agent.calculate_lending_capacity()
                
                # Simple lending decision
                if lending_capacity > 10000:
                    potential_borrowers = [a for a in self.agents.values() 
                                         if isinstance(a, HouseholdAgent) and a.credit_exposure < a.wealth * 0.5]
                    
                    if potential_borrowers:
                        borrower = random.choice(potential_borrowers)
                        loan_amount = min(lending_capacity * 0.1, 50000)
                        
                        if agent.liquid_balance >= loan_amount:
                            agent.liquid_balance -= loan_amount
                            borrower.liquid_balance += loan_amount
                            borrower.credit_exposure += loan_amount
    
    def _execute_redistribution(self, donor: HouseholdAgent) -> None:
        """Execute voluntary redistribution from donor"""
        # Find potential recipients
        recipients = [a for a in self.agents.values() 
                     if isinstance(a, HouseholdAgent) and a.wealth < donor.wealth * 0.5]
        
        if recipients:
            recipient = random.choice(recipients)
            amount = min(donor.liquid_balance * 0.05, 1000)  # Give up to 5% or $1000
            
            if self.execute_transaction(donor.agent_id, recipient.agent_id, amount, 'redistribution'):
                # Track redistribution
                if not hasattr(donor, 'redistribution_history'):
                    donor.redistribution_history = []
                donor.redistribution_history.append(amount)
    
    def calculate_system_metrics(self) -> Dict[str, Any]:
        """Calculate comprehensive system metrics"""
        households = [a for a in self.agents.values() if isinstance(a, HouseholdAgent)]
        firms = [a for a in self.agents.values() if isinstance(a, FirmAgent)]
        
        # Basic economic metrics
        total_wealth = sum(a.wealth for a in self.agents.values())
        total_income = sum(a.calculate_disposable_income() for a in households if hasattr(a, 'calculate_disposable_income'))
        total_employment = sum(a.employment_level for a in firms)
        
        # Inequality metrics
        wealths = [a.wealth for a in self.agents.values()]
        gini_coefficient = self._calculate_gini(wealths)
        
        # Monetary metrics
        money_supply = sum(a.liquid_balance for a in self.agents.values() if hasattr(a, 'liquid_balance'))
        
        metrics = {
            'time_step': self.time_step,
            'total_wealth': total_wealth,
            'total_income': total_income,
            'total_employment': total_employment,
            'unemployment_rate': 1 - (total_employment / len(households)) if households else 0,
            'gini_coefficient': gini_coefficient,
            'money_supply': money_supply,
            'velocity': total_income / money_supply if money_supply > 0 else 0,
            'num_agents': len(self.agents)
        }
        
        return metrics
    
    def _calculate_gini(self, values: List[float]) -> float:
        """Calculate Gini coefficient"""
        sorted_values = sorted(values)
        n = len(values)
        cumsum = np.cumsum(sorted_values)
        
        return (n + 1 - 2 * np.sum(cumsum) / cumsum[-1]) / n if cumsum[-1] > 0 else 0
    
    def execute_timestep(self) -> Dict[str, Any]:
        """Execute one simulation time step"""
        self.time_step += 1
        
        # Execute agent decisions in order
        self.step_household_decisions()
        self.step_firm_decisions()
        self.step_bank_decisions()
        
        # Apply monetary rules
        state_data = {
            'agents': list(self.agents.values()),
            'current_time': self.time_step,
            'money_supply': sum(a.liquid_balance for a in self.agents.values() 
                              if hasattr(a, 'liquid_balance'))
        }
        
        for rule in self.monetary_rules:
            rule.apply(state_data, {'type': 'timestep'})
        
        # Calculate metrics
        metrics = self.calculate_system_metrics()
        self.history.append(metrics)
        
        return metrics
    
    def run_simulation(self, duration: int, scenario: Optional[Dict] = None) -> Dict[str, Any]:
        """Run simulation for specified duration"""
        logger.info(f"Starting simulation for {duration} time steps")
        
        results = {
            'initial_metrics': self.calculate_system_metrics(),
            'time_series': [],
            'final_metrics': None,
            'monetary_rule_metrics': {}
        }
        
        for step in range(duration):
            # Apply scenario if active
            if scenario and scenario.get('start_time', 0) <= step <= scenario.get('end_time', duration):
                scenario['function'](self)
            
            # Execute time step
            metrics = self.execute_timestep()
            results['time_series'].append(metrics)
            
            if step % 100 == 0:
                logger.info(f"Completed step {step}/{duration}")
        
        results['final_metrics'] = self.calculate_system_metrics()
        
        # Collect monetary rule metrics
        for i, rule in enumerate(self.monetary_rules):
            results['monetary_rule_metrics'][f'rule_{i}'] = rule.get_metrics()
        
        logger.info("Simulation completed")
        return results
    
    def run_monte_carlo(self, num_runs: int, duration: int, scenario: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Run multiple simulation runs with different random seeds"""
        results = []
        
        for run_id in range(num_runs):
            # Reset with new seed
            self.reset(seed=self.random_seed + run_id)
            
            # Run simulation
            run_result = self.run_simulation(duration, scenario)
            run_result['run_id'] = run_id
            run_result['seed'] = self.random_seed + run_id
            
            results.append(run_result)
            
            if run_id % 10 == 0:
                logger.info(f"Completed Monte Carlo run {run_id}/{num_runs}")
        
        return results
    
    def reset(self, seed: Optional[int] = None) -> None:
        """Reset simulation to initial state"""
        if seed is not None:
            self.random_seed = seed
            random.seed(seed)
            np.random.seed(seed)
        
        self.time_step = 0
        self.history = []
        
        # Reset monetary rules
        for rule in self.monetary_rules:
            if hasattr(rule, '__init__'):
                rule.__init__()  # Reinitialize
    
    def save_state(self, filepath: str) -> None:
        """Save simulation state to file"""
        state = {
            'agents': {k: v.__dict__ for k, v in self.agents.items()},
            'network': self.network,
            'time_step': self.time_step,
            'history': self.history,
            'random_seed': self.random_seed
        }
        
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2, default=str)
    
    def load_state(self, filepath: str) -> None:
        """Load simulation state from file"""
        with open(filepath, 'r') as f:
            state = json.load(f)
        
        # Restore agents
        self.agents = {}
        for agent_id, agent_data in state['agents'].items():
            # Recreate agent objects based on type
            if 'HouseholdAgent' in agent_data.get('__class__', ''):
                agent = HouseholdAgent(**agent_data)
            elif 'FirmAgent' in agent_data.get('__class__', ''):
                agent = FirmAgent(**agent_data)
            elif 'BankAgent' in agent_data.get('__class__', ''):
                agent = BankAgent(**agent_data)
            else:
                agent = AgentState(**agent_data)
            
            self.agents[agent_id] = agent
        
        self.network = state.get('network')
        self.time_step = state.get('time_step', 0)
        self.history = state.get('history', [])
        self.random_seed = state.get('random_seed', 42)

def create_baseline_simulation(num_agents: int = 1000, random_seed: int = 42) -> BaselineABS:
    """Factory function to create baseline simulation"""
    sim = BaselineABS(num_agents, random_seed)
    
    # Initialize with realistic agent distribution
    agent_types = {
        'household': 0.7,
        'firm': 0.2,
        'bank': 0.1
    }
    
    sim.initialize_population(agent_types)
    sim.configure_network('small_world', k=4, p=0.1)
    
    return sim

if __name__ == "__main__":
    # Example usage
    sim = create_baseline_simulation(100, random_seed=12345)
    
    # Add monetary rules
    sim.add_monetary_rule(DemurrageRule(demurrage_rate=0.01))
    sim.add_monetary_rule(SufficiencyRule(sufficiency_threshold=40000))
    
    # Run simulation
    results = sim.run_simulation(365)
    
    print(f"Simulation completed. Final metrics:")
    print(f"Total wealth: {results['final_metrics']['total_wealth']:,.0f}")
    print(f"Gini coefficient: {results['final_metrics']['gini_coefficient']:.3f}")
    print(f"Unemployment rate: {results['final_metrics']['unemployment_rate']:.1%}")
    print(f"Money velocity: {results['final_metrics']['velocity']:.2f}")