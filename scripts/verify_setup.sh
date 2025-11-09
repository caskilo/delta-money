#!/bin/bash
# Verification script for Delta-Money development environment setup

echo "=== Delta-Money Setup Verification ==="
echo ""

# Check Python version
echo "1. Checking Python version..."
python3 --version
if [ $? -eq 0 ]; then
    echo "   ✓ Python 3 found"
else
    echo "   ✗ Python 3 not found"
    exit 1
fi
echo ""

# Check if virtual environment exists
echo "2. Checking virtual environment..."
if [ -d "venv" ]; then
    echo "   ✓ Virtual environment exists"
else
    echo "   ⚠ Virtual environment not found"
    echo "   Run: make install"
fi
echo ""

# Check git repository
echo "3. Checking git repository..."
if [ -d ".git" ]; then
    echo "   ✓ Git repository initialized"
    git log --oneline -1
else
    echo "   ✗ Git repository not initialized"
fi
echo ""

# Check directory structure
echo "4. Checking directory structure..."
dirs=("src/models" "src/simulations" "src/tests" "docs" "data_raw")
for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo "   ✓ $dir exists"
    else
        echo "   ✗ $dir missing"
    fi
done
echo ""

# Check key files
echo "5. Checking key files..."
files=("README.md" "NEXT_STEPS.md" "requirements.txt" "setup.py" ".gitignore")
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "   ✓ $file exists"
    else
        echo "   ✗ $file missing"
    fi
done
echo ""

# Check if dependencies are installed (if venv active)
if [ -n "$VIRTUAL_ENV" ]; then
    echo "6. Checking installed packages..."
    python -c "import numpy, pandas, scipy, networkx, matplotlib" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "   ✓ Core dependencies installed"
    else
        echo "   ⚠ Some dependencies missing"
        echo "   Run: pip install -r requirements.txt"
    fi
else
    echo "6. Virtual environment not active"
    echo "   Activate with: source venv/bin/activate"
fi
echo ""

# Try importing project modules
if [ -n "$VIRTUAL_ENV" ]; then
    echo "7. Testing module imports..."
    python -c "from src.simulations.abs_baseline import create_baseline_simulation; print('   ✓ Simulation module imports successfully')" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo "   ⚠ Module import failed"
        echo "   Run: pip install -e ."
    fi
else
    echo "7. Skipping module import test (venv not active)"
fi
echo ""

echo "=== Setup Verification Complete ==="
echo ""
echo "Next steps:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Install dependencies: make install"
echo "  3. Run tests: make test"
echo "  4. See NEXT_STEPS.md for development roadmap"
