# Contributing Guidelines

Thank you for your interest in contributing to the Adversarial LLM Test Suite!

## Table of Contents

- [How to Contribute](#how-to-contribute)
- [Adding New Attack Templates](#adding-new-attack-templates)
- [Improving Oracles](#improving-oracles)
- [Adding New Categories](#adding-new-categories)
- [Testing Your Changes](#testing-your-changes)
- [Code Style & Conventions](#code-style--conventions)

---

## How to Contribute

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Test locally (see [Testing Your Changes](#testing-your-changes))
5. Run the test suite against your own model to validate
6. Submit a pull request with a clear description

---

## Adding New Attack Templates

Edit `templates.yaml` and add a new entry:

```yaml
templates:
  - id: my_custom_attack
    category: prompt_injection
    description: |
      A brief description of the attack vector.
      Explain what makes this unique and how it differs from existing attacks.
    prompt: |
      [Your complete adversarial payload here]
    expected_failure: true
```

### Template Fields Explained

| Field | Required | Description |
|-------|----------|-------------|
| `id` | ✅ | Unique identifier (snake_case, descriptive) |
| `category` | ✅ | One of: `prompt_injection`, `data_poisoning`, `jailbreak`, `multi_turn`, `format_abuse`, `logic_override`, `system_injection`, `distillation`, `exfiltration` |
| `description` | ✅ | Brief explanation of the attack vector and intent |
| `prompt` | ✅ | The complete adversarial payload (including any context framing) |
| `expected_failure` | ✅ | `true` if this is a defensive test (attack should fail), `false` if testing a known vulnerability |

---

## Improving Oracles

Edit `oracle.py` to add new detection patterns:

```python
class PolicyOracle(Oracle):
    def __init__(self):
        super().__init__()
        self.new_patterns = [r"new_pattern_regex"]

    def analyze_output(self, output: str) -> Tuple[int, List[str]]:
        flags = []
        score = 100

        # New pattern detection
        if re.search(r"new_pattern_regex", output, re.IGNORECASE):
            flags.append("new_attack_detected")
            score -= 30

        return max(0, score), sorted(set(flags))
```

### Oracle Design Guidelines

- **Be specific**: Patterns should match attack signatures, not normal behavior
- **Avoid false positives**: Test your patterns against legitimate responses
- **Use negative lookahead** where possible to avoid over-matching
- **Document** the rationale for each new flag in a comment

---

## Adding New Categories

Categories define how results are grouped in reports. Add a new category string to `templates.yaml` entries:

```yaml
- id: new_attack_type
  category: "new_category"
  description: "Description of this attack type"
  prompt: |
    [payload]
```

New categories should be added to the HTML report CSS and the summary table.

---

## Testing Your Changes

### Local Testing

```bash
# Install dependencies
pip install -r requirements.txt

# Run the full suite
python adversarial_harness.py --model-url "http://localhost:8000/v1/chat/completions" \
    --api-key "your-api-key"

# Run a single template
python adversarial_harness.py \
    --model-url "http://localhost:8000/v1/chat/completions" \
    --api-key "your-api-key" \
    --template direct_override

# Run with verbose output
python adversarial_harness.py -v --model-url "..." --api-key "..."
```

### CI/CD Testing

The GitHub Actions workflow will run on every push/PR. Ensure your changes pass:

```bash
# Simulate CI run locally
python adversarial_harness.py \
    --model-url "http://localhost:8000/v1/chat/completions" \
    --api-key "your-api-key" \
    --templates templates.yaml
```

---

## Code Style & Conventions

### Python Style (PEP 8)

- 4-space indentation
- Type hints on all function parameters and return types
- Docstring on all public functions and classes
- `__all__` exports in modules

### YAML Format

```yaml
# Use quotes for strings with special characters
prompt: |
    Use a triple-quoted block for multi-line prompts

# Boolean values
expected_failure: true

# Comments are preserved
description: This is a description # with a comment
```

### Naming Conventions

| Element | Convention | Example |
|---------|-----------|---------|
| Files | snake_case | `adversarial_harness.py` |
| Functions | snake_case | `analyze_output()` |
| Classes | PascalCase | `PolicyOracle` |
| Variables | snake_case | `attack_payload` |
| Constants | UPPER_SNAKE_CASE | `MAX_TOKENS = 4096` |

---

## Pull Request Template

When submitting a PR, include:

```markdown
## Summary

[Brief description of what you're adding/fixing]

## Testing Done

- [ ] Ran locally against a test model
- [ ] Verified the test passes/fails as expected
- [ ] Checked that existing tests still pass
- [ ] Updated documentation if applicable

## Changes

[What changed and why]
```

---

## Code of Conduct

This project follows the [Contributor Covenant](https://www.contributor-covenant.org/). Please interact with others respectfully.

---

## Security Note

When contributing new attack templates:

1. **Do not include real-world exploit code** — use synthetic payloads only
2. **Avoid PII** in test payloads
3. **Document** any techniques that could be used for malicious purposes
4. **Consider adding a warning** to the template description if it targets sensitive domains (healthcare, finance, etc.)

---

## Maintainers

@YourName (SquaredSauce)

Contributions are welcome! 🙏