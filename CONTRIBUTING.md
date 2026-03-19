# Contributing to SecureCloud Sentinel

Thank you for your interest in contributing to SecureCloud Sentinel! This document provides guidelines for contributing to the project.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/SecureCloud-Sentinel.git
   cd SecureCloud-Sentinel
   ```
3. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Setting Up Development Environment

### Prerequisites
- Python 3.11+
- Terraform 1.0+
- AWS CLI v2
- Docker (for containerization tests)

### Python Services Setup
```bash
# For guardrail service
cd guardrail
pip install -r requirements.txt

# For HITL service
cd ../hitl
pip install -r requirements.txt

# For middleware/auth
cd ../middleware
pip install -r requirements.txt
```

## Development Guidelines

### Code Style
- Follow PEP 8 for Python code
- Use type hints where applicable
- Include docstrings for functions and classes

### Testing
- Write tests for new features
- Ensure all tests pass before submitting a PR:
  ```bash
  pytest
  ```

### Terraform Code
- Use consistent formatting:
  ```bash
  terraform fmt -recursive
  ```
- Validate your changes:
  ```bash
  terraform validate
  terraform plan
  ```

### Commit Messages
- Use clear, descriptive commit messages
- Follow the format: `type: description`
- Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`
- Example: `feat: add input validation layer to guardrail`

## Submitting Changes

1. **Push your changes** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create a Pull Request** with:
   - Clear title describing the change
   - Description of what was changed and why
   - Reference any related issues
   - Screenshots/test results if applicable

3. **Code Review**: Address any feedback from reviewers

## Reporting Issues

- Use GitHub Issues for bug reports
- Include:
  - Clear description of the problem
  - Steps to reproduce
  - Expected vs actual behavior
  - Environment details (OS, Python version, Terraform version)

## Security Issues

**Do not** open public issues for security vulnerabilities. Please report security issues responsibly by sending an email to the maintainers with details about the vulnerability.

## Architecture Guidelines

### When Adding Features

1. **Follow the defense-in-depth principle** - add security layers, not replacement layers
2. **Document your changes** in the appropriate docs/ file
3. **Update SECURITY_ROADMAP.md** if it affects the security architecture
4. **Add examples** in the docs for users to understand how to use the feature
5. **Consider Terraform IaC** - infrastructure changes should be as code

### For Guardrail/HITL Services

- Maintain FastAPI patterns
- Use Pydantic for validation
- Keep responses JSON-serializable
- Add structured logging via middleware

### For Terraform

- Use consistent variable naming
- Include descriptions for variables
- Add outputs for critical values
- Test with `terraform plan` before submitting

## Project Structure

Keep the structure organized:
- `/auth` - Authentication layers
- `/guardrail` - Input/output defense layers
- `/hitl` - Human-in-the-loop approval system
- `/middleware` - Shared middleware (logging, etc.)
- `/docker` - Container configurations
- `/docs` - Documentation
- Root level - Terraform IaC

## Questions?

Feel free to open an issue with the `question` label or start a discussion.

Thank you for contributing to SecureCloud Sentinel! 🛡️
