#!/usr/bin/env python3
"""
Baseline Monetary Rule Modules
Rationale: Implement three baseline monetary systems for comparison with self-balancing models
Summary: Constant money supply with interest, demurrage currency, and mutual credit systems
"""

import numpy as np
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import random
import math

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
class ConstantMoneySupplyRule(MonetaryRuleInterface):
    """Traditional monetary system with constant money supply and interest-bearing credit"""
    
    money_supply: float = 1000000.0
    base_interest_rate: float = 0.05
    inflation_target: float = 0.02
    
    # Tracking variables
    total_interest_paid: float = 0.0
    total_interest_earned: float = 0.0
    loan_count: int = 0
    default_count: int = 0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply constant money supply rules with interest"""
        if transaction.get('type') == 'loan_creation':
            return self._process_loan_creation(state, transaction)
        elif transaction.get('type') == 'loan_repayment':
            return self._process_loan_repayment(state, transaction)
        elif transaction.get('type') == 'interest_payment':
            return self._process_interest_payment(state, transaction)
        
        return {'rule_applied': False, 'rule_type': 'constant_money_supply'}
    
    def _process_loan_creation(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Process loan creation with interest calculation"""
        lender_id = transaction.get('lender_id')
        borrower_id = transaction.get('borrower_id')
        principal = transaction.get('principal', 0.0)
        
        agents = {agent.agent_id: agent for agent in state.get('agents', [])}
        
        if lender_id in agents and borrower_id in agents:
            lender = agents[lender_id]
            borrower = agents[borrower_id]
            
            # Calculate risk-adjusted interest rate
            risk_premium = self._calculate_risk_premium(borrower)
            interest_rate = self.base_interest_rate + risk_premium
            
            # Create loan contract
            loan_contract = {
                'lender_id': lender_id,
                'borrower_id': borrower_id,
                'principal': principal,
                'interest_rate': interest_rate,
                'outstanding_balance': principal,
                'created_at': state.get('current_time', 0)
            }
            
            # Update lender's loan portfolio
            if hasattr(lender, 'loan_portfolio'):
                lender.loan_portfolio.append(loan_contract)
            
            # Update borrower's credit exposure
            if hasattr(borrower, 'credit_exposure'):
                borrower.credit_exposure += principal
            
            self.loan_count += 1
            
            return {
                'rule_applied': True,
                'rule_type': 'constant_money_supply',
                'action': 'loan_created',
                'interest_rate': interest_rate,
                'risk_premium': risk_premium
            }
        
        return {'rule_applied': False, 'rule_type': 'constant_money_supply'}
    
    def _process_loan_repayment(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Process loan repayment"""
        borrower_id = transaction.get('borrower_id')
        amount = transaction.get('amount', 0.0)
        
        agents = {agent.agent_id: agent for agent in state.get('agents', [])}
        
        if borrower_id in agents:
            borrower = agents[borrower_id]
            
            # Reduce credit exposure
            if hasattr(borrower, 'credit_exposure'):
                borrower.credit_exposure = max(0, borrower.credit_exposure - amount)
            
            return {
                'rule_applied': True,
                'rule_type': 'constant_money_supply',
                'action': 'loan_repaid',
                'amount': amount
            }
        
        return {'rule_applied': False, 'rule_type': 'constant_money_supply'}
    
    def _process_interest_payment(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Process interest payment"""
        amount = transaction.get('amount', 0.0)
        self.total_interest_paid += amount
        
        # Interest payments represent wealth transfer from borrowers to lenders
        # In constant money supply, this can increase inequality
        
        return {
            'rule_applied': True,
            'rule_type': 'constant_money_supply',
            'action': 'interest_paid',
            'amount': amount
        }
    
    def _calculate_risk_premium(self, borrower: Any) -> float:
        """Calculate risk premium for borrower"""
        base_premium = 0.0
        
        # Wealth-based risk assessment
        if hasattr(borrower, 'wealth'):
            if borrower.wealth < 10000:
                base_premium += 0.05
            elif borrower.wealth > 100000:
                base_premium -= 0.02
        
        # Debt-to-income ratio
        if hasattr(borrower, 'credit_exposure') and hasattr(borrower, 'calculate_disposable_income'):
            income = borrower.calculate_disposable_income()
            if income > 0:
                debt_ratio = borrower.credit_exposure / income
                if debt_ratio > 2.0:
                    base_premium += 0.03
        
        return max(0, base_premium)
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update interest rate based on inflation and economic conditions"""
        current_inflation = system_metrics.get('inflation_rate', 0.0)
        unemployment_rate = system_metrics.get('unemployment_rate', 0.05)
        
        # Taylor rule approximation
        inflation_gap = current_inflation - self.inflation_target
        unemployment_gap = unemployment_rate - 0.05  # Natural rate
        
        # Adjust base rate
        if inflation_gap > 0.01:  # Inflation too high
            self.base_interest_rate += 0.005
        elif inflation_gap < -0.01:  # Inflation too low
            self.base_interest_rate -= 0.005
        
        # Also respond to unemployment (dual mandate)
        if unemployment_gap > 0.02:  # High unemployment
            self.base_interest_rate -= 0.0025
        elif unemployment_gap < -0.02:  # Low unemployment
            self.base_interest_rate += 0.0025
        
        # Keep within reasonable bounds
        self.base_interest_rate = max(0.001, min(0.15, self.base_interest_rate))
    
    def get_metrics(self) -> Dict[str, float]:
        """Return constant money supply metrics"""
        return {
            'money_supply': self.money_supply,
            'base_interest_rate': self.base_interest_rate,
            'total_interest_paid': self.total_interest_paid,
            'total_interest_earned': self.total_interest_earned,
            'active_loans': self.loan_count,
            'defaults': self.default_count,
            'net_interest_flow': self.total_interest_paid - self.total_interest_earned
        }

@dataclass
class DemurrageCurrencyRule(MonetaryRuleInterface):
    """Silvio Gesell's demurrage currency with stamped money"""
    
    demurrage_rate: float = 0.01  # 1% per period
    stamp_cost: float = 0.01
    frequency: str = 'monthly'  # How often to apply demurrage
    
    # Tracking variables
    total_demurrage_collected: float = 0.0
    stamp_revenue: float = 0.0
    velocity_increase: float = 0.0
    hoarding_reduction: float = 0.0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply demurrage to money holdings"""
        current_time = state.get('current_time', 0)
        
        # Check if it's time to apply demurrage
        if self._should_apply_demurrage(current_time):
            return self._apply_demurrage(state)
        
        return {'demurrage_applied': False, 'rule_type': 'demurrage'}
    
    def _should_apply_demurrage(self, current_time: int) -> bool:
        """Determine if demurrage should be applied at this time step"""
        if self.frequency == 'monthly':
            return current_time % 30 == 0
        elif self.frequency == 'weekly':
            return current_time % 7 == 0
        elif self.frequency == 'daily':
            return True
        else:
            return False
    
    def _apply_demurrage(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Apply demurrage to all money holdings"""
        agents = state.get('agents', [])
        total_collected = 0.0
        affected_agents = 0
        
        for agent in agents:
            if hasattr(agent, 'liquid_balance') and agent.liquid_balance > 0:
                # Calculate demurrage amount
                demurrage_amount = agent.liquid_balance * self.demurrage_rate
                
                # Apply demurrage
                agent.liquid_balance -= demurrage_amount
                total_collected += demurrage_amount
                affected_agents += 1
                
                # Track behavioral response
                if hasattr(agent, 'hoarding_behavior'):
                    # Demurrage discourages hoarding
                    agent.hoarding_behavior *= 0.95
        
        self.total_demurrage_collected += total_collected
        self.stamp_revenue += total_collected
        
        # Update system-wide metrics
        self._update_velocity_metrics(state)
        
        return {
            'demurrage_applied': True,
            'rule_type': 'demurrage',
            'amount_collected': total_collected,
            'affected_agents': affected_agents,
            'demurrage_rate': self.demurrage_rate
        }
    
    def _update_velocity_metrics(self, state: Dict[str, Any]) -> None:
        """Update velocity-related metrics based on demurrage effects"""
        # Estimate velocity increase based on demurrage discouraging hoarding
        base_velocity = state.get('base_velocity', 1.0)
        
        # Demurrage increases velocity by discouraging money holding
        velocity_boost = self.demurrage_rate * 10  # Empirical relationship
        self.velocity_increase = velocity_boost
        
        # Calculate hoarding reduction
        agents = state.get('agents', [])
        total_hoarding_reduction = 0.0
        
        for agent in agents:
            if hasattr(agent, 'liquid_balance') and hasattr(agent, 'wealth'):
                if agent.wealth > 0:
                    hoarding_ratio = agent.liquid_balance / agent.wealth
                    # Demurrage reduces hoarding ratio
                    reduction = hoarding_ratio * self.demurrage_rate * 0.5
                    total_hoarding_reduction += reduction
        
        self.hoarding_reduction = total_hoarding_reduction / max(1, len(agents))
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Adjust demurrage rate based on system performance"""
        current_velocity = system_metrics.get('velocity', 1.0)
        target_velocity = system_metrics.get('target_velocity', 2.0)
        
        # Adjust demurrage rate to achieve target velocity
        velocity_ratio = current_velocity / target_velocity
        
        if velocity_ratio < 0.8:  # Velocity too low
            self.demurrage_rate *= 1.1  # Increase demurrage
        elif velocity_ratio > 1.2:  # Velocity too high
            self.demurrage_rate *= 0.9  # Decrease demurrage
        
        # Keep within reasonable bounds
        self.demurrage_rate = max(0.002, min(0.05, self.demurrage_rate))
        
        # Also adjust based on inequality
        gini_coefficient = system_metrics.get('gini_coefficient', 0.3)
        if gini_coefficient > 0.4:  # High inequality
            self.demurrage_rate *= 1.05  # Slightly increase
    
    def get_metrics(self) -> Dict[str, float]:
        """Return demurrage currency metrics"""
        return {
            'demurrage_rate': self.demurrage_rate,
            'total_demurrage_collected': self.total_demurrage_collected,
            'stamp_revenue': self.stamp_revenue,
            'velocity_increase': self.velocity_increase,
            'hoarding_reduction': self.hoarding_reduction,
            'effective_cost_of_holding_money': self.demurrage_rate * 12  # Annualized
        }

@dataclass
class MutualCreditRule(MonetaryRuleInterface):
    """Mutual credit system with capped balances and no interest"""
    
    credit_limit: float = 10000.0  # Maximum negative balance
    balance_cap: float = 50000.0  # Maximum positive balance
    transaction_fee: float = 0.001  # 0.1% fee per transaction
    
    # Tracking variables
    total_credit_extended: float = 0.0
    total_fees_collected: float = 0.0
    balance_capped_accounts: int = 0
    credit_limit_hits: int = 0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply mutual credit rules to transaction"""
        if transaction.get('type') in ['payment', 'trade']:
            return self._process_mutual_credit_transaction(state, transaction)
        elif transaction.get('type') == 'credit_check':
            return self._check_credit_availability(state, transaction)
        
        return {'rule_applied': False, 'rule_type': 'mutual_credit'}
    
    def _process_mutual_credit_transaction(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Process transaction under mutual credit rules"""
        sender_id = transaction.get('sender_id')
        receiver_id = transaction.get('receiver_id')
        amount = transaction.get('amount', 0.0)
        
        agents = {agent.agent_id: agent for agent in state.get('agents', [])}
        
        if sender_id in agents and receiver_id in agents:
            sender = agents[sender_id]
            receiver = agents[receiver_id]
            
            # Check if sender has sufficient credit capacity
            if hasattr(sender, 'liquid_balance'):
                new_sender_balance = sender.liquid_balance - amount
                
                # Check against credit limit
                if new_sender_balance < -self.credit_limit:
                    self.credit_limit_hits += 1
                    return {
                        'rule_applied': True,
                        'rule_type': 'mutual_credit',
                        'action': 'transaction_rejected',
                        'reason': 'credit_limit_exceeded'
                    }
                
                # Check if receiver would exceed balance cap
                if hasattr(receiver, 'liquid_balance'):
                    new_receiver_balance = receiver.liquid_balance + amount
                    
                    if new_receiver_balance > self.balance_cap:
                        self.balance_capped_accounts += 1
                        amount = self.balance_cap - receiver.liquid_balance
                        new_receiver_balance = self.balance_cap
                
                # Apply transaction fee
                fee = amount * self.transaction_fee
                net_amount = amount - fee
                
                # Update balances
                sender.liquid_balance = new_sender_balance
                receiver.liquid_balance = receiver.liquid_balance + net_amount
                
                self.total_fees_collected += fee
                
                # Track credit extension
                if new_sender_balance < 0:
                    self.total_credit_extended += abs(new_sender_balance)
                
                return {
                    'rule_applied': True,
                    'rule_type': 'mutual_credit',
                    'action': 'transaction_processed',
                    'amount': net_amount,
                    'fee': fee,
                    'sender_balance': new_sender_balance,
                    'receiver_balance': receiver.liquid_balance
                }
        
        return {'rule_applied': False, 'rule_type': 'mutual_credit'}
    
    def _check_credit_availability(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Check available credit for agent"""
        agent_id = transaction.get('agent_id')
        agents = {agent.agent_id: agent for agent in state.get('agents', [])}
        
        if agent_id in agents:
            agent = agents[agent_id]
            
            if hasattr(agent, 'liquid_balance'):
                available_credit = self.credit_limit + agent.liquid_balance
                return {
                    'rule_applied': True,
                    'rule_type': 'mutual_credit',
                    'action': 'credit_check',
                    'available_credit': max(0, available_credit),
                    'current_balance': agent.liquid_balance
                }
        
        return {'rule_applied': False, 'rule_type': 'mutual_credit'}
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update mutual credit parameters based on system performance"""
        # Adjust credit limits based on system stability
        velocity = system_metrics.get('velocity', 1.0)
        gini_coefficient = system_metrics.get('gini_coefficient', 0.3)
        
        # Higher velocity suggests more active trading - can support higher credit limits
        if velocity > 2.0:
            self.credit_limit *= 1.05
        elif velocity < 0.5:
            self.credit_limit *= 0.95
        
        # Tighter limits if inequality is high
        if gini_coefficient > 0.4:
            self.balance_cap *= 0.9
            self.credit_limit *= 0.9
        
        # Keep within reasonable bounds
        self.credit_limit = max(5000, min(50000, self.credit_limit))
        self.balance_cap = max(25000, min(100000, self.balance_cap))
        
        # Adjust transaction fees based on system needs
        if system_metrics.get('default_rate', 0) > 0.05:
            self.transaction_fee *= 1.1  # Increase fees to build reserves
        else:
            self.transaction_fee *= 0.95  # Decrease fees when stable
        
        self.transaction_fee = max(0.0005, min(0.005, self.transaction_fee))
    
    def get_metrics(self) -> Dict[str, float]:
        """Return mutual credit system metrics"""
        return {
            'credit_limit': self.credit_limit,
            'balance_cap': self.balance_cap,
            'transaction_fee': self.transaction_fee,
            'total_credit_extended': self.total_credit_extended,
            'total_fees_collected': self.total_fees_collected,
            'balance_capped_accounts': self.balance_capped_accounts,
            'credit_limit_hits': self.credit_limit_hits,
            'credit_utilization_rate': self.total_credit_extended / (self.credit_limit * 1000)  # Assuming 1000 agents
        }

class HybridMonetaryRule(MonetaryRuleInterface):
    """Hybrid system combining elements of multiple monetary rules"""
    
    def __init__(self, rules: List[MonetaryRuleInterface], weights: List[float]):
        self.rules = rules
        self.weights = weights
        self.total_weight = sum(weights)
        
        # Validate weights
        if abs(self.total_weight - 1.0) > 0.001:
            # Normalize weights
            self.weights = [w / self.total_weight for w in weights]
            self.total_weight = 1.0
    
    def apply(self, state: Dict[str, Any], transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Apply weighted combination of monetary rules"""
        results = []
        
        for rule, weight in zip(self.rules, self.weights):
            if random.random() < weight:  # Apply rule with probability = weight
                result = rule.apply(state, transaction)
                result['weight'] = weight
                results.append(result)
        
        # Aggregate results
        aggregated = {
            'rule_applied': any(r.get('rule_applied', False) for r in results),
            'rule_type': 'hybrid',
            'component_results': results,
            'effective_rules': len(results)
        }
        
        return aggregated
    
    def update_parameters(self, system_metrics: Dict[str, float]) -> None:
        """Update all component rules"""
        for rule in self.rules:
            rule.update_parameters(system_metrics)
        
        # Optionally adjust weights based on performance
        self._update_weights(system_metrics)
    
    def _update_weights(self, system_metrics: Dict[str, float]) -> None:
        """Dynamically adjust rule weights based on performance"""
        # This is a simplified version - in practice would use more sophisticated optimization
        gini_coefficient = system_metrics.get('gini_coefficient', 0.3)
        velocity = system_metrics.get('velocity', 1.0)
        
        # Adjust weights based on system goals
        if gini_coefficient > 0.35:  # High inequality
            # Favor rules that reduce inequality (like demurrage)
            for i, rule in enumerate(self.rules):
                if isinstance(rule, DemurrageRule):
                    self.weights[i] *= 1.1
        
        if velocity < 1.5:  # Low velocity
            # Favor rules that increase velocity
            for i, rule in enumerate(self.rules):
                if isinstance(rule, DemurrageRule):
                    self.weights[i] *= 1.05
        
        # Re-normalize weights
        total = sum(self.weights)
        self.weights = [w / total for w in self.weights]
    
    def get_metrics(self) -> Dict[str, float]:
        """Return hybrid system metrics"""
        metrics = {
            'hybrid_weights': self.weights,
            'num_component_rules': len(self.rules)
        }
        
        # Aggregate component metrics
        for i, rule in enumerate(self.rules):
            rule_metrics = rule.get_metrics()
            for key, value in rule_metrics.items():
                metrics[f'rule_{i}_{key}'] = value
        
        return metrics

def create_baseline_rules() -> Dict[str, MonetaryRuleInterface]:
    """Factory function to create baseline monetary rule modules"""
    
    rules = {
        'constant_money_supply': ConstantMoneySupplyRule(
            money_supply=1000000.0,
            base_interest_rate=0.05,
            inflation_target=0.02
        ),
        
        'demurrage_currency': DemurrageCurrencyRule(
            demurrage_rate=0.01,
            frequency='monthly'
        ),
        
        'mutual_credit': MutualCreditRule(
            credit_limit=10000.0,
            balance_cap=50000.0,
            transaction_fee=0.001
        )
    }
    
    return rules

def create_comparison_suite() -> Dict[str, MonetaryRuleInterface]:
    """Create a suite of rules for comparison studies"""
    
    suite = {}
    
    # Baseline rules
    baseline_rules = create_baseline_rules()
    suite.update(baseline_rules)
    
    # Variations of demurrage rules
    suite['demurrage_low'] = DemurrageCurrencyRule(demurrage_rate=0.005)
    suite['demurrage_high'] = DemurrageCurrencyRule(demurrage_rate=0.02)
    suite['demurrage_weekly'] = DemurrageCurrencyRule(demurrage_rate=0.0025, frequency='weekly')
    
    # Variations of mutual credit rules
    suite['mutual_credit_strict'] = MutualCreditRule(
        credit_limit=5000.0,
        balance_cap=25000.0,
        transaction_fee=0.002
    )
    
    suite['mutual_credit_permissive'] = MutualCreditRule(
        credit_limit=20000.0,
        balance_cap=100000.0,
        transaction_fee=0.0005
    )
    
    # Hybrid rules
    suite['hybrid_demurrage_credit'] = HybridMonetaryRule(
        rules=[
            DemurrageCurrencyRule(demurrage_rate=0.005),
            MutualCreditRule(credit_limit=10000.0)
        ],
        weights=[0.5, 0.5]
    )
    
    suite['hybrid_interest_demurrage'] = HybridMonetaryRule(
        rules=[
            ConstantMoneySupplyRule(base_interest_rate=0.03),
            DemurrageCurrencyRule(demurrage_rate=0.008)
        ],
        weights=[0.7, 0.3]
    )
    
    return suite

if __name__ == "__main__":
    # Test the baseline rules
    rules = create_baseline_rules()
    
    # Create mock state and transaction
    mock_state = {
        'agents': [],
        'current_time': 30,
        'money_supply': 1000000.0
    }
    
    mock_transaction = {
        'type': 'loan_creation',
        'lender_id': 'bank_1',
        'borrower_id': 'household_1',
        'principal': 10000.0
    }
    
    print("Testing baseline monetary rules:")
    for name, rule in rules.items():
        result = rule.apply(mock_state, mock_transaction)
        print(f"\n{name}: {result}")
        print(f"Metrics: {rule.get_metrics()}")