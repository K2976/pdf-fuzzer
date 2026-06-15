# Privacy-Safe Educational PDF Generator

Generate original, unique educational PDF documents — fully offline, with no AI, no user data, and no copyrighted content.

## Features

- **Privacy-first**: Zero user data ingested. All content sourced from bundled JSON datasets.
- **Offline operation**: Works entirely offline after installation.
- **No AI/LLM**: Content variation via combinatorial selection, not generation.
- **Unique every time**: SHA-256 content fingerprinting + SQLite duplicate tracking.
- **Rich PDFs**: Sections, facts, examples, tables, review questions, callout boxes, SVG diagrams.
- **Quality scoring**: Composite 0–100 document quality score.
- **Full metadata**: Title, author, keywords, subject, creation date.

## Quick Start

```bash
# Install
pip install -e .

# Generate a PDF
pdf-generator generate --subject mathematics

# List available subjects
pdf-generator subjects

# View generation history
pdf-generator history
```

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd pdf-fuzzer

# Install in development mode
pip install -e ".[dev,api]"
```

## Usage

### CLI

```bash
# Generate a mathematics PDF
pdf-generator generate --subject mathematics --pages 5

# Generate with custom author
pdf-generator generate --subject science --author-mode custom --custom-author "Academic Content Workshop"

# Show statistics
pdf-generator stats

# Validate an existing PDF
pdf-generator validate output/some_doc.pdf
```

### REST API

```bash
# Start the API server
pdf-generator serve --port 8000

# Generate via API
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{"subject": "mathematics", "num_pages": 5}'
```

## Development

```bash
make install-dev   # Install with dev + API dependencies
make test          # Run tests
make lint          # Lint code
make format        # Format code
make typecheck     # Type check
```

## Project Structure

```
src/pdf_generator/   # Main package
├── cli/             # CLI commands
├── api/             # REST API
├── core/            # Orchestrator, config, exceptions
├── content/         # Dataset loading, selection, mixing
├── rendering/       # PDF building, section builders
├── validation/      # PDF validation, quality scoring
├── persistence/     # SQLite database layer
└── utils/           # Hashing, ID generation
data/                # JSON datasets, templates, assets
tests/               # Unit + integration tests
```

## License

MIT
