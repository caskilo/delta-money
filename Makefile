# Makefile for Delta-Money project
# Provides convenient commands for common development tasks

.PHONY: help install test clean lint format docs

help:
	@echo "Delta-Money Development Commands:"
	@echo "  make install    - Install dependencies and setup development environment"
	@echo "  make test       - Run all tests with coverage"
	@echo "  make test-fast  - Run tests without slow tests"
	@echo "  make clean      - Remove build artifacts and cache files"
	@echo "  make lint       - Check code style (requires flake8)"
	@echo "  make format     - Format code (requires black)"
	@echo "  make docs       - Generate documentation"
	@echo "  make run-sim    - Run basic simulation example"

install:
	python3 -m venv venv
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt
	. venv/bin/activate && pip install -e .
	@echo "Installation complete. Activate with: source venv/bin/activate"

test:
	pytest src/tests/ -v --cov=src --cov-report=html --cov-report=term

test-fast:
	pytest src/tests/ -v -m "not slow"

test-unit:
	pytest src/tests/ -v -m unit

test-integration:
	pytest src/tests/ -v -m integration

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	@echo "Cleaned build artifacts and cache files"

lint:
	@echo "Checking code style..."
	flake8 src/ --max-line-length=100 --ignore=E203,W503

format:
	@echo "Formatting code..."
	black src/ --line-length=100

docs:
	@echo "Documentation is in docs/ directory"
	@echo "See docs/index.md for comprehensive documentation index"

run-sim:
	python -c "from src.simulations.abs_baseline import create_baseline_simulation; \
	           sim = create_baseline_simulation(100, 42); \
	           print('Simulation created with 100 agents'); \
	           print('Run sim.run_simulation(365) to execute')"

# Development workflow
dev-setup: install
	@echo "Development environment ready!"
	@echo "Run 'source venv/bin/activate' to activate"

# Quick validation
validate: test-fast lint
	@echo "Quick validation complete!"
