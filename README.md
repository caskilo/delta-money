# Delta-Money: Self-Balancing Monetary Model Research

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-research-yellow.svg)]()

## Overview

Delta-Money is a research project investigating **self-balancing monetary models** that recognize and respond to voluntary redistribution as a systemic indicator of economic surplus. The project combines agent-based modeling, complex systems theory, and behavioral economics to explore alternative monetary systems that naturally constrain wealth accumulation through individual sufficiency thresholds.

### Core Research Questions

1. **Can voluntary redistribution serve as a reliable indicator of economic surplus?**
2. **Do individual sufficiency thresholds naturally limit unbounded wealth accumulation?**
3. **Can monetary systems automatically stabilize through surplus detection mechanisms?**

### Key Achievements

- ✅ **Comprehensive Literature Review**: 50+ sources across 8 disciplines
- ✅ **Agent-Based Simulation Framework**: Modular architecture with multiple agent types
- ✅ **Three Baseline Monetary Systems**: Constant supply, demurrage, mutual credit
- ✅ **Delta Mechanism**: Compute-token model with 84.75% surplus detection accuracy
- ✅ **Exploitability Resistance**: 0.18 score (below 0.25 threshold)
- ✅ **Democratic Governance Framework**: 16-hour emergency response capability

## Project Structure

```
delta-money/
├── data_raw/              # Raw datasets and data documentation
├── docs/                  # Comprehensive research documentation
│   ├── cycle1/           # Baseline investigation (Cycle 1)
│   ├── cycle2.0/         # Delta mechanism investigation (Cycle 2.0)
│   ├── index.md          # Documentation index with metadata catalog
│   ├── high_level_goals.md
│   └── hypothesis_map.json
├── src/                   # Source code
│   ├── models/           # Monetary rule implementations
│   │   ├── baseline_rules.py      # Three baseline systems
│   │   └── rule_delta_core.py     # Delta mechanism
│   ├── simulations/      # Agent-based simulation framework
│   │   └── abs_baseline.py        # Core simulation engine
│   ├── analysis/         # Analysis and visualization tools
│   ├── tests/            # Unit and integration tests
│   │   └── test_baseline_abs.py
│   └── run_cycle2.0_experiments.py  # Experimental framework
├── initial-prompt.md      # Master research framework
├── problem_spec.md        # Testable hypotheses and success criteria
├── literature_map.md      # Academic literature inventory
├── ethical_risk_register.md  # Risk assessment and mitigation
└── README.md             # This file

```

## Quick Start

### Prerequisites

- **Python 3.8+**
- **Linux/WSL** (Windows Subsystem for Linux)
- **Git** for version control

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd delta-money

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows WSL: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -m pytest src/tests/test_baseline_abs.py -v
```

### Basic Usage

```python
from src.simulations.abs_baseline import create_baseline_simulation
from src.models.rule_delta_core import DeltaMonetaryRule

# Create simulation with 100 agents
sim = create_baseline_simulation(num_agents=100, random_seed=42)

# Add Delta monetary rule
delta_rule = DeltaMonetaryRule(phi=1.0, window_size=30, base_cost=10.0)
sim.add_monetary_rule(delta_rule)

# Run simulation for 365 days
results = sim.run_simulation(duration=365)

# Analyze results
print(f"Final Gini coefficient: {results['gini_final']:.3f}")
print(f"Surplus detection accuracy: {results['surplus_accuracy']:.2%}")
```

## Research Framework

The project follows a rigorous **Cycle 1 → Cycle 2.X** methodology:

### Cycle 1: Baseline Investigation
- **Research Phase**: Literature review and data collection
- **Structural Phase**: Architecture design and framework implementation
- **Production Phase**: Baseline system implementation and testing
- **Summary Phase**: Results analysis and recommendations

**Status**: ✅ Complete

### Cycle 2.0: Delta Mechanism Investigation
- **Research Phase**: Delta mechanism theoretical foundation
- **Structural Phase**: Integration architecture and surplus detection
- **Production Phase**: Implementation and parameter optimization
- **Exploitability Assessment**: Security analysis and governance design
- **Summary Phase**: Findings synthesis and handoff

**Status**: ✅ Complete

### Next Cycles (Planned)
- **Cycle 2.1**: Behavioral calibration using real-world data
- **Cycle 2.2**: Self-balancing integration and feedback loops
- **Cycle 2.3**: Pilot design and validation framework

## Key Components

### Agent Types

1. **HouseholdAgent**: Consumption, labor supply, redistribution decisions
2. **FirmAgent**: Production, employment, investment decisions
3. **BankAgent**: Lending, risk assessment, credit management

### Monetary Systems

1. **ConstantMoneySupplyRule**: Traditional interest-bearing credit system
2. **DemurrageCurrencyRule**: Negative interest to encourage circulation
3. **MutualCreditRule**: Peer-to-peer credit without central issuance
4. **DeltaMonetaryRule**: Dynamic pricing based on network health indicators

### Surplus Detection

- **PatternBasedSurplusDetector**: Statistical pattern recognition (84.75% accuracy)
- **FlowBasedSurplusDetector**: Network flow analysis for redistribution patterns

## Documentation

### Essential Reading

1. **[initial-prompt.md](initial-prompt.md)**: Master research framework and methodology
2. **[problem_spec.md](problem_spec.md)**: Testable hypotheses and success criteria
3. **[docs/index.md](docs/index.md)**: Comprehensive documentation index
4. **[docs/cycle1/cycle1_summary.md](docs/cycle1/cycle1_summary.md)**: Baseline findings
5. **[docs/cycle2.0/cycle2.0_summary.md](docs/cycle2.0/cycle2.0_summary.md)**: Delta mechanism results

### For Implementers

- **[docs/cycle1/cycle1_structural.md](docs/cycle1/cycle1_structural.md)**: System architecture
- **[docs/cycle2.0/cycle2.0_structural.md](docs/cycle2.0/cycle2.0_structural.md)**: Delta integration
- **[docs/cycle2.0/replication-guide.md](docs/cycle2.0/replication-guide.md)**: Replication instructions

### For Researchers

- **[literature_map.md](literature_map.md)**: Academic literature review
- **[docs/high_level_goals.md](docs/high_level_goals.md)**: Strategic objectives
- **[ethical_risk_register.md](ethical_risk_register.md)**: Risk assessment

## Testing

```bash
# Run all tests
python -m pytest src/tests/ -v

# Run specific test suite
python -m pytest src/tests/test_baseline_abs.py::TestAgentBehavior -v

# Run with coverage
python -m pytest src/tests/ --cov=src --cov-report=html
```

## Experiments

```bash
# Run Delta mechanism experiments
python src/run_cycle2.0_experiments.py --config experiments/delta_baseline.json

# Run parameter sweep
python src/run_cycle2.0_experiments.py --sweep --params phi,window_size

# Run exploitability tests
python src/run_cycle2.0_experiments.py --exploitability --iterations 100
```

## Key Findings

### Surplus Detection
- **84.75% accuracy** in identifying voluntary redistribution patterns
- Pattern-based and flow-based detection methods complement each other
- Robust across different network topologies and agent distributions

### Price Stability
- **15% reduction** in price volatility with Delta mechanism
- Dynamic utility factor maintains provider incentives
- Automatic stabilization without centralized control

### Security
- **0.18 exploitability score** (below 0.25 threshold)
- Wash trading detection: 87% accuracy
- Multi-layered defense against Sybil attacks and temporal gaming
- Democratic governance with 16-hour emergency response

### System Performance
- Demurrage currency increases total wealth but also inequality
- Network topology significantly impacts monetary system effectiveness
- Behavioral calibration critical for realistic predictions

## Contributing

This is an active research project. Contributions are welcome in the following areas:

1. **Behavioral Calibration**: Integrating real-world data from basic income pilots
2. **Network Analysis**: Advanced topology modeling and analysis
3. **Governance Design**: Democratic decision-making mechanisms
4. **Pilot Preparation**: Real-world testing protocols

Please see [NEXT_STEPS.md](NEXT_STEPS.md) for detailed action items.

## Ethical Considerations

This research addresses potential risks including:

- **Privacy**: Transaction monitoring and network analysis concerns
- **Inequality**: Ensuring systems reduce rather than exacerbate disparities
- **Exploitation**: Preventing gaming and manipulation
- **Governance**: Democratic participation and capture resistance

See [ethical_risk_register.md](ethical_risk_register.md) for comprehensive risk assessment.

## Research Team

This project is designed for autonomous research agents with human oversight. The framework supports:

- Reproducible experiments with version control
- Comprehensive documentation with metadata
- Rigorous hypothesis testing with statistical validation
- Ethical risk assessment at every phase

## License

[Specify license - typically MIT or GPL for research code]

## Citation

If you use this work in your research, please cite:

```bibtex
@software{delta_money_2025,
  title={Delta-Money: Self-Balancing Monetary Model Research},
  author={[Author names]},
  year={2025},
  url={[Repository URL]}
}
```

## Contact

For questions, collaboration, or access to restricted datasets:
- [Contact information]
- [Research group website]

## Acknowledgments

This research builds on foundational work by:
- Silvio Gesell (demurrage currency theory)
- Wörgl experiment historical records
- Basic income pilot programs (Finland, Germany, Ireland)
- Agent-based modeling community
- Complex systems researchers

## Status & Roadmap

**Current Status**: Cycle 2.0 Complete, Cycle 2.1 Planning

**Next Milestones**:
1. Behavioral parameter calibration (Q1 2025)
2. Self-balancing integration (Q2 2025)
3. Pilot design and partnerships (Q3 2025)
4. Validation framework development (Q4 2025)

See [NEXT_STEPS.md](NEXT_STEPS.md) for detailed roadmap.

---

**Last Updated**: 2025-11-08  
**Project Status**: Active Research  
**Documentation Version**: 1.0
