# Agent Instructions - FotoDuplicadas

## Setup & Execution
- **Environment**: Use the provided virtual environment `venv`.
- **Installation**: `python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt`
- **Run App**: `source venv/bin/activate && python main.py`

## Verification
- **Run All Tests**: `source venv/bin/activate && PYTHONPATH=. pytest tests/`
- **Crucial**: `PYTHONPATH=.` must be set to avoid `ModuleNotFoundError` when running pytest from the root.

## Architecture & Quirks
- **Config**: `config.json` defines `supported_extensions` and a default `similarity_threshold`.
- **Custom Similarity**: The UI allows overriding the threshold via a percentage slider. Conversion to Hamming distance (0-64) is handled by `comparator.percent_to_threshold` using: `int(64 * (1 - percent / 100))`.
- **UI Selection**: In `ui.py`, the `Listbox` contains both group headers and file paths. File paths are prefixed with `  - `. Selection logic must strictly filter for this prefix before attempting file operations.
- **Image Preview**: The GUI features a preview pane that updates on `<<ListboxSelect>>`. Images are resized using `PIL.Image.thumbnail` for display.
- **Threading**: Heavy operations (scanning, hashing) are wrapped in `threading.Thread` in `ui.py` to prevent the Tkinter GUI from freezing. Use `root.after()` for GUI updates from these threads.
- **Similarity**: Uses Perceptual Hashing (pHash) via `imagehash`. Similarity is measured by Hamming distance (0-64; lower = more similar).
