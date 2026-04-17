# Agent Instructions - FotoDuplicadas

## Setup & Execution
- **Environment**: Use the provided virtual environment `venv`.
- **Installation**: `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
- **Run App**: `source venv/bin/activate && python main.py`

## Verification
- **Run All Tests**: `source venv/bin/activate && PYTHONPATH=. pytest tests/`
- **Crucial**: `PYTHONPATH=.` must be set to avoid `ModuleNotFoundError` when running pytest from the root.

## Architecture & Quirks
- **Config**: `config.json` defines `supported_extensions` and `similarity_threshold`. Any change to scanning or similarity logic must first consider this file.
- **UI Selection**: In `ui.py`, the `Listbox` contains both group headers and file paths. File paths are prefixed with `  - `. Selection logic must strictly filter for this prefix before attempting file operations.
- **Threading**: Heavy operations (scanning, hashing) are wrapped in `threading.Thread` in `ui.py` to prevent the Tkinter GUI from freezing. Use `root.after()` for GUI updates from these threads.
- **Similarity**: Uses Perceptual Hashing (pHash) via `imagehash`. Similarity is measured by Hamming distance (lower = more similar).
