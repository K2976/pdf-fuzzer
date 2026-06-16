# Installation Guide

The Privacy-Safe Educational PDF Generator is built with Python 3.10+ and relies on standard data science and PDF generation libraries.

## Prerequisites
- **Python 3.10** or higher
- **Git** (for cloning the repository)
- **pip** (Python package installer)

---

## Standard Installation (CLI Only)

For standard users who only intend to use the Command Line Interface (CLI).

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-org/privacy-safe-pdf-generator.git
   cd privacy-safe-pdf-generator
   ```

2. **Create and activate a virtual environment (Recommended)**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   # OR: venv\Scripts\activate  # On Windows
   ```

3. **Install the package**
   ```bash
   pip install -e .
   ```

4. **Verify the installation**
   ```bash
   pdf-generator --help
   ```

---

## Server Installation (CLI + REST API)

If you intend to host the generator as a microservice, you will need the optional API dependencies (FastAPI, Uvicorn).

1. **Follow Steps 1 & 2 from the Standard Installation.**
2. **Install with API dependencies**
   ```bash
   pip install -e ".[api]"
   ```
3. **Verify API server**
   ```bash
   pdf-generator serve --port 8000
   ```

---

## Developer Installation

For developers intending to modify the source code, run tests, or build new dataset parsers.

1. **Follow Steps 1 & 2 from the Standard Installation.**
2. **Install with all development tools**
   ```bash
   pip install -e ".[dev,api]"
   ```
   *(Alternatively, run `make install-dev` if you have `make` installed).*

3. **Run the test suite**
   ```bash
   make test
   ```

---

## Troubleshooting

- **Missing fonts or SVGs**: Ensure you run the application from a context where the `data/` directory is accessible, or configure the `PDFGEN_DATA_DIR` environment variable to point to the absolute path of the `data/` directory.
- **SQLite locked errors**: The generator uses a local SQLite database (`~/.pdf_generator/tracker.db`). If you run multiple concurrent processes (without the API), you may encounter locks. Using the API (`pdf-generator serve`) is recommended for highly concurrent generation.
