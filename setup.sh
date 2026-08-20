# Adversarial LLM Test Suite Setup Script

This script initializes your repository, creates all necessary files, and prepares you for pushing to GitHub.

## Prerequisites

- Python 3.10+ installed
- Git installed (`git --version`)
- SSH key set up for GitHub authentication

## Usage

```bash
# Clone the repo (or create a fresh one)
git clone https://github.com/SquaredSauce/adversarial-llm-test-suite.git
cd adversarial-llm-test-suite

# Run the setup script
./setup.sh

# Verify the repo is ready
git status
```

## Configuration

Add your GitHub credentials:

```bash
# For SSH (recommended)
git remote add origin https://github.com/SquaredSauce/adversarial-llm-test-suite.git

# Or for HTTPS with a personal access token
git remote set-url origin https://x-oauth-token:YOUR_TOKEN@github.com/SquaredSauce/adversarial-llm-test-suite.git
```

## Commit and Push

```bash
git add .
git commit -m "Initial commit: Adversarial LLM Test Suite"
git push -u origin main
```

## Troubleshooting

### SSH Connection Issues

```bash
# Generate a new key if needed
ssh-keygen -t ed25519 -C "your_email@example.com"

# Copy the public key to your GitHub account
cat ~/.ssh/id_ed25519.pub | ssh-add

# Test the connection
ssh -T git@github.com
```

### Permissions Issues (Windows)

If you encounter permission errors on Windows, try:

```bash
# Run PowerShell in Admin mode and execute
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Or create a `.gitignore` file to ignore the `.venv` folder:

```bash
git add .
git commit -m "Initial commit"
git push origin main
```

## Next Steps

1. **Add your GitHub Actions secrets** (see `.github/workflows/test-runner.yml`)
2. **Configure your LLM API endpoint** in environment variables
3. **Run the first test suite** to verify everything works

---

## Quick Reference

| Command | Purpose |
|---------|---------|
| `git status` | Check what's been staged |
| `git add .` | Stage all files |
| `git commit -m "message"` | Commit changes |
| `git push origin main` | Push to GitHub |
| `python adversarial_harness.py` | Run the test suite |
| `python adversarial_harness.py --help` | See all options |

---

**Note:** Before pushing publicly, consider adding `.venv/` and `adversarial_logs/` to `.gitignore` to avoid exposing sensitive data.