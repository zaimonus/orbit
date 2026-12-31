# https://just.systems

default:
    just --list

# Install dependencies and pre-commit hooks
install: install-deps install-hooks

# Sync project and dev dependencies with uv
install-deps:
    uv sync --group dev

# Install pre-commit git hooks
install-hooks:
    uv run pre-commit install

format:
    uv run ruff format

fix:
    uv run ruff check --fix

ty:
    uv run ty check

check: format fix ty

test:
    uv run pytest

# Run the test suite with coverage
coverage:
    uv run pytest --cov=orbit --cov-report=term-missing

# Run all pre-commit hooks on all files
pre-commit:
    uv run pre-commit run --all-files

# Remove caches and build artifacts
clean:
    rm -rf .pytest_cache .ruff_cache .coverage dist
    find . -type d -name __pycache__ -prune -exec rm -rf {} +
