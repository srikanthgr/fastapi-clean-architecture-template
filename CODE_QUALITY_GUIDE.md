# Code Quality Tools Guide for FastAPI Clean Architecture

## 🎯 Overview

This project implements a comprehensive code quality system using industry-standard tools to ensure high code quality, security, and maintainability across all layers of the clean architecture.

## 🛠️ Quality Tools Implemented

### **1. Linters**

#### **Ruff** (Primary Linter)
- **Purpose**: Fast Python linter and formatter (replaces flake8, isort, black)
- **Configuration**: `ruff.toml`
- **Usage**:
  ```bash
  # Check for issues
  uv run ruff check clean_architecture/ tests/
  
  # Fix issues automatically
  uv run ruff check --fix clean_architecture/ tests/
  
  # Format code
  uv run ruff format clean_architecture/ tests/
  ```

#### **Autoflake**
- **Purpose**: Removes unused imports and variables
- **Usage**:
  ```bash
  # Check for unused code
  uv run autoflake --check --recursive clean_architecture/ tests/
  
  # Remove unused code
  uv run autoflake --in-place --recursive --remove-all-unused-imports --remove-unused-variables clean_architecture/ tests/
  ```

#### **isort**
- **Purpose**: Sorts imports in Python modules
- **Configuration**: `pyproject.toml` (isort section)
- **Usage**:
  ```bash
  # Check import order
  uv run isort --check-only clean_architecture/ tests/
  
  # Sort imports
  uv run isort clean_architecture/ tests/
  ```

#### **Black**
- **Purpose**: Formats Python code for readability
- **Configuration**: `pyproject.toml` (black section)
- **Usage**:
  ```bash
  # Check formatting
  uv run black --check clean_architecture/ tests/
  
  # Format code
  uv run black clean_architecture/ tests/
  ```

### **2. Loggers**

#### **Loguru** (Advanced Logging)
- **Purpose**: Replaces Python's built-in logger with advanced features
- **Location**: `clean_architecture/cross_cutting/logging/logger.py`
- **Features**:
  - Structured logging with context
  - Automatic log rotation
  - Colored console output
  - Performance logging decorators
  - Layer-specific loggers

**Usage**:
```python
from clean_architecture.cross_cutting.logging.logger import get_domain_logger

logger = get_domain_logger("user_entity")
logger.info("User created successfully", user_id=user.id)
```

### **3. Security Scanners**

#### **Bandit**
- **Purpose**: Vulnerability scanning for security issues
- **Configuration**: `.bandit`
- **Usage**:
  ```bash
  # Scan for security issues
  uv run bandit -r clean_architecture/ -f json -o bandit-report.json
  ```

#### **Safety**
- **Purpose**: Python dependency vulnerability scanner
- **Usage**:
  ```bash
  # Check dependencies for vulnerabilities
  uv run safety check --json --output safety-report.json
  ```

### **4. Type Checkers**

#### **MyPy**
- **Purpose**: Static type checking
- **Configuration**: `pyproject.toml` (mypy section)
- **Usage**:
  ```bash
  # Type check code
  uv run mypy clean_architecture/
  ```

#### **Pylance** (VS Code)
- **Purpose**: Type checking in VS Code
- **Configuration**: Automatically configured with VS Code Python extension

## 🚀 Quick Start

### **1. Setup Development Environment**
```bash
# Run the setup script
uv run python setup_dev.py
```

### **2. Run Quality Checks**
```bash
# Run all quality checks
uv run python quality_check.py

# Run specific checks
uv run ruff check clean_architecture/
uv run mypy clean_architecture/
uv run bandit -r clean_architecture/
```

### **3. Run Tests**
```bash
# Run all tests
uv run python run_tests.py

# Run specific test layers
uv run pytest tests/unit/domain/ -v
uv run pytest tests/integration/ -v
```

## 📋 Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit:

```bash
# Install pre-commit hooks
uv run pre-commit install

# Run hooks manually
uv run pre-commit run --all-files
```

## 🔧 Configuration Files

| Tool | Configuration File | Purpose |
|------|-------------------|---------|
| Ruff | `ruff.toml` | Linting and formatting rules |
| Black | `pyproject.toml` | Code formatting |
| isort | `pyproject.toml` | Import sorting |
| MyPy | `pyproject.toml` | Type checking |
| Bandit | `.bandit` | Security scanning |
| Pre-commit | `.pre-commit-config.yaml` | Git hooks |

## 📊 Quality Metrics

### **Code Coverage**
- Target: >90% coverage
- Command: `uv run pytest --cov=clean_architecture --cov-report=html`

### **Type Coverage**
- Target: >95% type coverage
- Command: `uv run mypy clean_architecture/`

### **Security Score**
- Target: No high/critical vulnerabilities
- Command: `uv run bandit -r clean_architecture/`

## 🎯 Quality Standards

### **Code Style**
- Line length: 88 characters (Black standard)
- Import sorting: isort with Black profile
- Unused code: Automatically removed by Autoflake
- Formatting: Consistent with Black

### **Type Safety**
- All public functions must have type hints
- Use `mypy` for static type checking
- Avoid `Any` type where possible

### **Security**
- No hardcoded secrets
- Regular dependency vulnerability scanning
- Security-focused code reviews

### **Testing**
- Unit tests for all layers
- Integration tests for workflows
- >90% code coverage
- Async/await support

## 🔄 CI/CD Integration

### **GitHub Actions** (Example)
```yaml
name: Quality Checks
on: [push, pull_request]
jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: uv sync --extra dev
      - run: uv run python quality_check.py
      - run: uv run python run_tests.py
```

## 📈 Benefits

### **1. Code Quality**
- Consistent code style across the project
- Early detection of bugs and issues
- Improved readability and maintainability

### **2. Security**
- Automated vulnerability scanning
- Secure coding practices enforcement
- Dependency security monitoring

### **3. Developer Experience**
- Automated formatting and linting
- Pre-commit hooks prevent bad commits
- Clear error messages and suggestions

### **4. Team Collaboration**
- Consistent code style for all developers
- Automated quality checks in CI/CD
- Clear quality standards and guidelines

## 🛠️ Troubleshooting

### **Common Issues**

1. **Ruff errors**: Run `uv run ruff check --fix clean_architecture/`
2. **Import errors**: Run `uv run isort clean_architecture/`
3. **Formatting issues**: Run `uv run black clean_architecture/`
4. **Type errors**: Check MyPy output and add type hints
5. **Security issues**: Review Bandit output and fix vulnerabilities

### **Getting Help**

- Check tool documentation
- Run `uv run python quality_check.py` for comprehensive check
- Review configuration files for custom rules
- Use `--help` flag with any tool for usage information

## 🎉 Conclusion

This comprehensive quality system ensures that your FastAPI Clean Architecture project maintains high standards of code quality, security, and maintainability. All tools are integrated and work together to provide a seamless development experience.

**Happy coding! 🚀**
