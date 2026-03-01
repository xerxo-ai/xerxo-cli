#!/bin/bash
# Xerxo CLI Installer
# Usage: curl -fsSL https://xerxo.ai/install.sh | bash

set -e

BOLD="\033[1m"
GREEN="\033[32m"
YELLOW="\033[33m"
RED="\033[31m"
RESET="\033[0m"

echo -e "${BOLD}Xerxo CLI Installer${RESET}"
echo "===================="
echo ""

# Detect OS
OS="unknown"
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
    OS="windows"
fi

echo -e "Detected OS: ${GREEN}$OS${RESET}"

# Check for Python
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
fi

if [ -z "$PYTHON_CMD" ]; then
    echo -e "${RED}Error: Python not found${RESET}"
    echo ""
    echo "Please install Python 3.10 or higher:"
    if [ "$OS" == "macos" ]; then
        echo "  brew install python"
    elif [ "$OS" == "linux" ]; then
        echo "  sudo apt install python3 python3-pip  # Debian/Ubuntu"
        echo "  sudo dnf install python3 python3-pip  # Fedora"
    else
        echo "  Download from https://python.org"
    fi
    exit 1
fi

# Check Python version
PY_VERSION=$($PYTHON_CMD -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo -e "Python version: ${GREEN}$PY_VERSION${RESET}"

# Check for pip
PIP_CMD=""
if command -v pip3 &> /dev/null; then
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    PIP_CMD="pip"
elif $PYTHON_CMD -m pip --version &> /dev/null; then
    PIP_CMD="$PYTHON_CMD -m pip"
fi

if [ -z "$PIP_CMD" ]; then
    echo -e "${YELLOW}pip not found, attempting to install...${RESET}"
    
    if [ "$OS" == "macos" ]; then
        if command -v brew &> /dev/null; then
            brew install python
            PIP_CMD="pip3"
        else
            echo -e "${RED}Please install Homebrew first: https://brew.sh${RESET}"
            exit 1
        fi
    elif [ "$OS" == "linux" ]; then
        if command -v apt &> /dev/null; then
            sudo apt update && sudo apt install -y python3-pip
        elif command -v dnf &> /dev/null; then
            sudo dnf install -y python3-pip
        elif command -v yum &> /dev/null; then
            sudo yum install -y python3-pip
        fi
        PIP_CMD="pip3"
    fi
fi

if [ -z "$PIP_CMD" ]; then
    echo -e "${RED}Error: Could not install pip${RESET}"
    exit 1
fi

echo -e "Using pip: ${GREEN}$PIP_CMD${RESET}"
echo ""

# Install xerxo
echo -e "${BOLD}Installing Xerxo CLI...${RESET}"
$PIP_CMD install --upgrade xerxo

# Verify installation
if command -v xerxo &> /dev/null; then
    echo ""
    echo -e "${GREEN}✓ Xerxo CLI installed successfully!${RESET}"
    echo ""
    xerxo --version
    echo ""
    echo -e "${BOLD}Quick Start:${RESET}"
    echo "  xerxo setup      # Configure your CLI"
    echo "  xerxo agent chat # Chat with AI agent"
    echo "  xerxo tui        # Launch terminal UI"
    echo "  xerxo --help     # See all commands"
else
    echo ""
    echo -e "${YELLOW}Installation complete, but 'xerxo' not in PATH${RESET}"
    echo ""
    echo "Try running:"
    echo "  $PYTHON_CMD -m xerxo --version"
    echo ""
    echo "Or add pip's bin directory to your PATH:"
    if [ "$OS" == "macos" ] || [ "$OS" == "linux" ]; then
        echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
        echo "  # Add this line to ~/.bashrc or ~/.zshrc"
    fi
fi
