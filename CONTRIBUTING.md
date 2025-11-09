# Contributing to Delta-Money

Thank you for your interest in contributing to the Delta-Money project! This document provides guidelines for contributing to the research and codebase.

## Getting Started

1. **Read the Documentation**
   - Start with [README.md](README.md) for project overview
   - Review [initial-prompt.md](initial-prompt.md) for research framework
   - Check [NEXT_STEPS.md](NEXT_STEPS.md) for current priorities

2. **Set Up Development Environment**
   ```bash
   # Clone repository
   git clone <repository-url>
   cd delta-money
   
   # Install dependencies
   make install
   # or manually:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   pip install -e .
   
   # Run tests to verify setup
   make test
   ```

3. **Understand the Codebase**
   - `src/models/` - Monetary rule implementations
   - `src/simulations/` - Agent-based simulation framework
   - `src/tests/` - Test suite
   - `docs/` - Research documentation

## How to Contribute

### Reporting Issues

- Use GitHub Issues to report bugs or suggest features
- Include:
  - Clear description of the issue
  - Steps to reproduce (for bugs)
  - Expected vs. actual behavior
  - Python version and OS
  - Relevant code snippets or error messages

### Code Contributions

1. **Fork and Branch**
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

2. **Follow Code Standards**
   - Python 3.8+ compatible
   - PEP 8 style guide (100 character line length)
   - Type hints for function signatures
   - Comprehensive docstrings
   - Unit tests for new functionality

3. **Write Tests**
   - Add tests for new features
   - Ensure existing tests pass
   - Aim for >90% code coverage
   ```bash
   make test
   ```

4. **Document Changes**
   - Update docstrings
   - Add examples if applicable
   - Update relevant documentation files

5. **Commit Guidelines**
   - Clear, descriptive commit messages
   - Reference issue numbers when applicable
   - Format: `type: brief description`
   - Types: feat, fix, docs, test, refactor, style

6. **Submit Pull Request**
   - Describe changes and motivation
   - Link related issues
   - Ensure CI passes

### Research Contributions

- **Literature Review**: Add sources to `literature_map.md`
- **Data Collection**: Document in `data_raw/README.md`
- **Experimental Results**: Follow Cycle X.X documentation format
- **Hypothesis Testing**: Update `problem_spec.md`

## Development Workflow

### Running Tests
```bash
# All tests with coverage
make test

# Fast tests only (skip slow tests)
make test-fast

# Specific test file
pytest src/tests/test_baseline_abs.py -v

# Specific test
pytest src/tests/test_baseline_abs.py::TestAgentBehavior::test_household_income -v
```

### Code Quality
```bash
# Check style
make lint

# Format code
make format

# Clean build artifacts
make clean
```

### Running Simulations
```bash
# Basic simulation
python examples/01_basic_simulation.py

# Parameter sweep
python src/run_cycle2.0_experiments.py --config experiments/config.json
```

## Priority Areas

See [NEXT_STEPS.md](NEXT_STEPS.md) for current priorities:

1. **Model Development** (IMMEDIATE)
   - Implement CharityAgent and CentralLedgerAgent
   - Refactor code architecture
   - Enhance documentation

2. **Parameter Estimation** (HIGH)
   - Data collection and cleaning
   - Behavioral calibration
   - Model validation

3. **Pilot Design** (MEDIUM)
   - Pilot scope definition
   - Recruitment strategy
   - Evaluation framework

## Code Review Process

- All contributions require review
- Reviewers check:
  - Code quality and style
  - Test coverage
  - Documentation completeness
  - Alignment with project goals
- Address feedback promptly
- Maintain respectful, constructive dialogue

## Research Ethics

- Follow ethical guidelines in `ethical_risk_register.md`
- Protect participant privacy
- Document all data sources and transformations
- Obtain necessary approvals for human subjects research
- Report null results and failures

## Communication

- **Issues**: For bugs, features, questions
- **Pull Requests**: For code contributions
- **Discussions**: For research questions and design decisions

## License

By contributing, you agree that your contributions will be licensed under the same license as the project (see LICENSE file).

## Questions?

If you have questions about contributing, please:
1. Check existing documentation
2. Search closed issues
3. Open a new issue with the "question" label

Thank you for contributing to Delta-Money!
