#!/bin/bash
# Xerxo CLI PyPI Publishing Script
# Usage: ./scripts/publish.sh [testpypi|pypi]

set -e

TARGET=${1:-testpypi}

echo "=== Xerxo CLI Publisher ==="
echo "Target: $TARGET"
echo ""

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf dist/ build/ *.egg-info

# Build package
echo "Building package..."
python -m build

# Check package
echo "Checking package..."
twine check dist/*

# Upload
if [ "$TARGET" == "testpypi" ]; then
    echo "Uploading to TestPyPI..."
    echo "Note: You'll need TestPyPI credentials or token"
    echo ""
    echo "To upload manually:"
    echo "  twine upload --repository testpypi dist/*"
    echo ""
    echo "To install from TestPyPI:"
    echo "  pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ xerxo"
    echo ""
    read -p "Upload to TestPyPI now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        twine upload --repository testpypi dist/*
    fi
elif [ "$TARGET" == "pypi" ]; then
    echo "Uploading to PyPI..."
    echo "Note: You'll need PyPI credentials or token"
    echo ""
    echo "To upload manually:"
    echo "  twine upload dist/*"
    echo ""
    read -p "Upload to PyPI now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        twine upload dist/*
    fi
else
    echo "Unknown target: $TARGET"
    echo "Usage: ./scripts/publish.sh [testpypi|pypi]"
    exit 1
fi

echo ""
echo "=== Done ==="
