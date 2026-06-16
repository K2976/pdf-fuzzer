# Contributing to Privacy-Safe Educational PDF Generator

First off, thank you for considering contributing to the Privacy-Safe Educational PDF Generator! It's people like you that make this tool reliable and powerful.

## Core Philosophy: Privacy First

Before contributing code or data, please ensure your contributions align with our core philosophy:
1. **Zero External Requests at Runtime**: The generator must remain 100% offline. Do not add API calls, telemetry, or external asset loading.
2. **No Generative AI**: All content must be sourced deterministically from local datasets. Do not add LLM or Generative AI integrations.
3. **No Personal Data**: Datasets, code examples, and tests must never contain real personal names, emails, internal file paths, or system user data.

## Development Workflow

1. **Fork the Repository** and clone it locally.
2. **Install Development Dependencies**:
   ```bash
   make install-dev
   ```
3. **Create a Branch**: `git checkout -b feature/your-feature-name`
4. **Make your Changes**.
5. **Run Tests and Validation**:
   ```bash
   make test
   make lint
   make typecheck
   ```
   *We enforce strict type checking with MyPy and linting with Ruff.*
6. **Submit a Pull Request**.

## Contributing Datasets

We welcome the expansion of our educational datasets! However, to protect the privacy and copyright integrity of the project, all datasets must adhere to the following rules:

- **JSON Format Only**: Datasets must match the schema defined in `src/pdf_generator/content/pool.py`.
- **Factual & Technical Only**: Use the Knowledge Extraction Pipeline script (`scripts/generate_datasets.py`) to harvest pure facts, equations, or definitions. Do not submit datasets containing creatively written paragraphs or copyrighted essays.
- **Verification**: Ensure your dataset passes the load verification locally (`pdf-generator subjects`).

## Reporting Bugs

Please use the GitHub Issue Tracker to report bugs. Include:
1. Your Operating System and Python version.
2. The exact CLI command or API request you ran.
3. The full error stack trace (run with `--verbose`).
4. Whether the bug is consistently reproducible.
