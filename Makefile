.PHONY: install install-dev test lint format typecheck clean run generate

install:
	pip install -e .

install-dev:
	pip install -e ".[dev,api]"

test:
	pytest tests/ -v --tb=short

test-cov:
	pytest tests/ -v --tb=short --cov=pdf_generator --cov-report=term-missing

lint:
	ruff check src/ tests/

format:
	ruff format src/ tests/

typecheck:
	mypy src/pdf_generator/

clean:
	rm -rf build/ dist/ *.egg-info src/*.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

generate:
	python -m pdf_generator generate --subject mathematics

serve:
	python -m pdf_generator serve
