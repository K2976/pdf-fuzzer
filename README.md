# Privacy-Safe Educational PDF Generator

The **Privacy-Safe Educational PDF Generator** is a robust, production-ready tool designed to autonomously generate unique, high-quality educational documents. 

Designed with a strict **Privacy-First** philosophy, this application operates 100% offline, requires zero user data, uses no generative AI or LLMs at runtime, and guarantees zero leakage of personal, local, or systemic metadata.

---

## 🌟 Features

- **100% Offline & Private:** Once installed, the application requires no internet access. No API keys, no telemetry, no tracking.
- **Zero Generative AI:** Content variation is achieved through a massive Combinatorial Knowledge Extraction architecture rather than unpredictable LLMs.
- **Rich Educational Formats:** Automatically generates documents featuring structured sections, isolated facts, real-world examples, tabular data, callout boxes, SVG diagrams, and review quizzes.
- **Guaranteed Uniqueness:** Employs SHA-256 fingerprinting and an internal SQLite repository to mathematically ensure duplicate documents are never generated.
- **Local Web Application:** Includes a built-in, modern, offline-first web dashboard to generate PDFs, view history, and explore analytics directly in your browser.
- **Strict Validation & Quality Scoring:** Every generated PDF is structurally evaluated, scored (0–100), and scanned by a privacy validator to ensure no OS-level metadata leaks into the final file.

---

## 🚀 Installation

For comprehensive installation instructions, including virtual environment setup and API dependencies, see [INSTALL.md](INSTALL.md).

### Quick Start
```bash
git clone https://github.com/your-org/privacy-safe-pdf-generator.git
cd privacy-safe-pdf-generator
pip install -e .
```

---

## 📖 Usage Examples

### Command Line Interface (CLI)
The CLI is the primary way to interact with the generator.

```bash
# Generate a standard 5-page mathematics document
pdf-generator generate --subject mathematics

# Generate a 10-page cybersecurity guide
pdf-generator generate --subject cybersecurity --pages 10

# List all available educational subjects
pdf-generator subjects

# View generation database history and metrics
pdf-generator history
pdf-generator stats

# Validate an existing generated PDF
pdf-generator validate output/my_document.pdf
```

### Local Web Application
The generator includes a premium, local web interface! You can generate documents, browse history, explore datasets, and view analytics directly from your browser without needing an internet connection.

```bash
# Start the web server
pdf-generator serve --port 8000
```
Then simply open `http://localhost:8000` in your web browser. The frontend requires no separate Node.js build process and is served directly by FastAPI.

### REST API
The generator also ships with a fully typed FastAPI server for programmatic generation.

```bash
# Start the API server on port 8000
pdf-generator serve --port 8000
```
```bash
# Trigger a generation via cURL
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{"subject": "physics", "num_pages": 3, "author_mode": "random"}'
```

---

## 👥 Author Modes

To further ensure privacy, the generator masks document authorship using dynamic author pools. You can control this via the `--author-mode` flag.

1. **Anonymous (Default)**: Uses a random generic organizational name (e.g., *"Knowledge Archive"*, *"Curriculum Development Initiative"*).
2. **Random**: Generates a realistic, professional human name from a procedurally generated pool of 1,000 identities (e.g., *"Adam Diaz"*).
3. **Custom**: Allows you to explicitly provide a specific author name using the `--custom-author` flag.

```bash
pdf-generator generate --subject networking --author-mode random
```

---

## 🛡️ Privacy Guarantees & Validation System

The generator implements a **defense-in-depth** validation system:

1. **Extraction Validation**: Evaluates the PDF's internal structure to ensure text is fully extractable and machine-readable.
2. **Metadata Validation**: Ensures the document contains proper internal metadata without leaking file paths or local configuration data.
3. **Privacy Sweep**: Every document is scanned at byte-level to ensure the current operating system username, local absolute paths, or machine hostnames have not accidentally leaked into the content or metadata.

Documents that fail privacy validation are silently discarded and regenerated.

---

## 📚 Dataset Architecture

Instead of AI, the application relies on massive, static JSON datasets stored in `data/datasets/`. 
These datasets are compiled using a strict **Knowledge Extraction Pipeline** that harvests pure, factual, and technical knowledge (definitions, formulas, standards) to ensure zero copyrighted creative phrasing is ingested. 

The engine combinatorially selects and organizes this data, resulting in over a billion possible unique document permutations per subject.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
