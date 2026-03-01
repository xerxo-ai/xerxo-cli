# Publishing Xerxo CLI

## Prerequisites

1. **PyPI Account**: Create accounts at:
   - Production: https://pypi.org/account/register/
   - Test (optional): https://test.pypi.org/account/register/

2. **API Tokens**: Create API tokens at:
   - Production: https://pypi.org/manage/account/token/
   - Test: https://test.pypi.org/manage/account/token/

3. **Tools Installed**:
   ```bash
   pip install build twine
   ```

---

## Step 1: Build the Package

```bash
cd /app/xerxo-cli

# Clean previous builds
rm -rf dist/ build/ *.egg-info

# Build
python -m build

# Verify the build
ls -la dist/
# Should show:
# - xerxo-1.0.2.tar.gz
# - xerxo-1.0.2-py3-none-any.whl
```

## Step 2: Test on TestPyPI (Optional)

```bash
# Upload to TestPyPI
python -m twine upload --repository testpypi dist/*

# Test installation
pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ xerxo
```

## Step 3: Publish to Production PyPI

```bash
# Upload to PyPI (will prompt for credentials or use token)
python -m twine upload dist/*

# Or with token directly:
python -m twine upload --username __token__ --password pypi-YOUR_TOKEN_HERE dist/*
```

## Step 4: Verify Installation

```bash
# Install from PyPI
pip install xerxo

# Verify
xerxo --version
xerxo --help
```

---

## Homebrew Publishing

### Option A: Create Your Own Tap

1. **Create a GitHub repo** named `homebrew-tap`

2. **Add the formula**:
   ```bash
   # In your homebrew-tap repo
   mkdir Formula
   cp xerxo.rb Formula/xerxo.rb
   ```

3. **Update the formula** with actual SHA256:
   ```bash
   # Get SHA256 of the PyPI package
   curl -sL https://files.pythonhosted.org/packages/source/x/xerxo/xerxo-1.0.2.tar.gz | shasum -a 256
   ```

4. **Users can install via**:
   ```bash
   brew tap YOUR_USERNAME/tap
   brew install xerxo
   ```

### Option B: Submit to Homebrew Core

For popular packages, you can submit to homebrew-core:

1. Fork https://github.com/Homebrew/homebrew-core
2. Add formula to `Formula/x/xerxo.rb`
3. Create Pull Request

Requirements for homebrew-core:
- Package must be stable and well-maintained
- Must have significant user base
- Formula must pass all Homebrew tests

---

## Updated Homebrew Formula

After PyPI publish, update `homebrew/xerxo.rb`:

```ruby
class Xerxo < Formula
  include Language::Python::Virtualenv

  desc "AI-powered business operations CLI - chat with agents, run workflows"
  homepage "https://xerxo.ai"
  url "https://files.pythonhosted.org/packages/source/x/xerxo/xerxo-1.0.2.tar.gz"
  sha256 "ACTUAL_SHA256_HERE"  # Get from: shasum -a 256 xerxo-1.0.2.tar.gz
  license "MIT"

  depends_on "python@3.11"

  def install
    virtualenv_install_with_resources
  end

  test do
    system "#{bin}/xerxo", "--version"
  end
end
```

---

## Quick Commands

```bash
# Build
cd /app/xerxo-cli && rm -rf dist/ && python -m build

# Publish to PyPI
twine upload dist/*

# Get SHA256 for Homebrew
shasum -a 256 dist/xerxo-1.0.2.tar.gz
```

---

## Post-Publish Checklist

- [ ] Verify `pip install xerxo` works
- [ ] Test `xerxo setup` wizard
- [ ] Test `xerxo agent chat`
- [ ] Test `xerxo tui`
- [ ] Update Homebrew formula with SHA256
- [ ] Tag release on GitHub: `git tag v1.0.2 && git push --tags`
- [ ] Create GitHub Release with changelog
