# File Integrity Monitor (FIM)

A blue-team Python CLI tool that creates a **SHA-256 baseline** of a directory and checks for unauthorized **added**, **modified**, or **deleted** files.

> **Zero external dependencies** — built with the Python standard library.

## Usage

```bash
# 1. Create a baseline
python fim.py init ./important_folder -o baseline.json

# 2. Check for integrity changes
python fim.py check ./important_folder -b baseline.json
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```
