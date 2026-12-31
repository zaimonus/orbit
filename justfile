# https://just.systems

default:
    just --list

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
