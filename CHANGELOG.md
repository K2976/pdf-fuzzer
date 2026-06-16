# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-16

### Added
- **Core Generator Engine**: Initial release of the combinatorial, offline PDF generator.
- **Dataset Architecture**: Integrated 14 vast educational datasets across subjects like Physics, Mathematics, Cybersecurity, and SwiftUI.
- **Knowledge Extraction Pipeline**: Added Wikipedia parsing script that extracts pure, technical facts and definitions without ingesting copyrighted creative writing.
- **Privacy Validation Suite**: Added strict `PDFValidator` ensuring no OS usernames, absolute local paths, or hostnames leak into generated documents.
- **Dynamic Authorship**: Added `AuthorProvider` with 3 modes (`anonymous`, `random`, `custom`) backed by a pool of 1,000 generated names and 100 organizational titles.
- **Quality Scorer**: Implemented an automated 0–100 quality scoring metric based on content diversity, structural completeness, and text density.
- **SQLite Tracking**: Integrated a local SQLite duplicate tracker using SHA-256 content hashes to guarantee 0% duplicate generation.
- **REST API**: Bundled an optional FastAPI web server for programmatic document generation.
- **Resilience Mechanisms**: Added robust exception handling for filesystem permissions, malformed JSON datasets, and SQLite lock scenarios.
- **Benchmarking Suite**: Included `scripts/benchmark.py` capable of analyzing similarity and generation performance at massive scales.

### Changed
- Complete visual overhaul of PDF outputs, implementing modern aesthetics, dynamic ReportLab styling, and clean cover page typography.
- Eliminated all hardcoded developer information, transitioning from a personal prototype to a fully sanitized public tool.

### Removed
- Removed legacy test files containing hardcoded absolute paths and local machine usernames.
