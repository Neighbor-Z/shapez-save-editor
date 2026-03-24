# Shapez.io Save File Editor

A Flask-based tool for decoding, editing, and re-encoding the game [shapez.io](https://github.com/tobspr-games/shapez.io) save files (`.bin`). Built with a Python Flask backend to handle the complex custom binary parsing, and a clean frontend featuring a hierarchical tree editor for safe and easy JSON modifications.

## Features
- **Native Python Decompression:** Ports the custom JS logic of shapez.io into Python, including:
  - Base110 character decoding & compression.
  - Custom dictionary mapping for shrinking repetitive JSON keys.
  - LZ-String compression/decompression using the exact URI-safe alphabet.
  - Automatic CRC32 or SHA-1 validation and header regeneration.
- **Interactive Tree Editor:** Explore massive save files smoothly using `jsoneditor`, which allows you to inspect deep data layers, edit variables, and change value types safely.
- **Light Theme UI:** A clean, minimalistic, and bright UI.

## Requirements
- Python 3.8+ (Tested on 3.12)
- `pip`

## Installation
1. Navigate to the project directory in your terminal:
   ```bash
   cd path/to/shapez-save-editor
   ```
2. Install the necessary Python dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```

## Usage
1. Start the Flask local server:
   ```bash
   python3 app.py
   ```
2. Open your web browser and navigate to:

   ```
   http://127.0.0.1:8000
   ```

3. Click "Open Save File (.bin)" and select your shapez.io savegame.
   - Typically found at: `~/Library/Preferences/shapez.io/saves/` on macOS
   - While `%appdata%\shapez.io\saves\` on Windows.
4. Edit the hierarchy as heavily as you want.
5. Hit **Compile & Download** to receive an encoded, ready-to-load `.bin` file!
