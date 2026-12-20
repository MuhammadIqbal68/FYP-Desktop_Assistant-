# XERO – A Friendly AI Assistant

XERO is a Python-based desktop assistant project with a futuristic HUD-style interface and an English speech-to-text module. The project currently includes a PyQt6 desktop UI prototype, standalone speech-recognition functionality, and intent-classification datasets.

> **Project status:** The desktop interface contains demonstration data and simulated plugin/settings behavior. The speech-to-text module works as a separate component; the repository does not yet show a complete integration between speech recognition, an AI conversation engine, and the desktop UI.

## Features

### 1. XERO Desktop Interface

The desktop interface is built with **PyQt6** and includes:

- Futuristic HUD-style dashboard with an animated AI core.
- Dark and light appearance modes.
- Customizable accent colors and preset color options.
- System-monitor-style metric displays.
- Activity log and command-input area.
- Microphone and push-to-talk controls in the UI.
- Settings panels for appearance, system, plugins, memory, and audio.
- Demo plugin manager and plugin configuration interface.
- Local UI state saved in `XERO_ui/xero_state.json`.
- Keyboard shortcuts:
  - `F1` — Toggle fullscreen.
  - `F4` — Toggle microphone state.
  - `Esc` — Interrupt the current UI activity.

Some dashboard values, news content, plugins, and memory entries are demo data.

### 2. Speech-to-Text

The separate speech-to-text module uses **Faster-Whisper** to transcribe English speech.

Available modes:

- **Continuous listening:** Listens for speech and transcribes after a period of silence.
- **Push-to-talk:** Hold `Space` to record and release it to transcribe. Press `Esc` to exit.

The current configuration uses the Whisper `base` model, CPU execution with `int8` compute, and English language recognition.

### 3. Intent Classification Dataset

The `Dataset/` directory contains CSV and JSON dataset files intended for intent-classification work. It also includes a text file linking to the Hugging Face dataset used as a reference.

Dataset files:
- `aria_intent_dataset_100k.json`
- `customized.csv`
- `dataset.csv`
- `simplified_dataset.csv`
- `dataset.link.txt`

The repository does not currently include a documented training or evaluation pipeline for these datasets.

## Project Structure

```text
Project/
│
├── main.py
│
├── Dataset/
│   ├── aria_intent_dataset_100k.json
│   ├── customized.csv
│   ├── dataset.csv
│   ├── dataset.link.txt
│   └── simplified_dataset.csv
│
├── Speech to text/
│   ├── config.py
│   ├── stt_engine.py
│   └── test_stt.py
│
└── XERO_ui/
    ├── main.py
    ├── ui.py
    └── xero_state.json
```

`Project/main.py` is currently empty. The desktop UI is launched from `XERO_ui/main.py`, while the speech-to-text test program is launched from `Speech to text/test_stt.py`.

## Requirements

- Python 3.10 or newer is recommended.
- A working microphone for speech recognition.
- Audio input support on your operating system.

### Python dependencies

Install the dependencies with:

```bash
pip install PyQt6
pip install faster-whisper sounddevice numpy pynput
```

The speech-recognition dependencies may require additional system audio libraries or microphone permissions depending on your operating system.

## Installation

1. Clone the repository:

   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   ```

2. Move into the project directory:

   ```bash
   cd Project
   ```

3. Install the dependencies:

   ```bash
   pip install PyQt6 faster-whisper sounddevice numpy pynput
   ```

## Running the Project

### Launch the XERO desktop UI

From the project root:

```bash
cd XERO_ui
python main.py
```

### Run the speech-to-text module

Open a separate terminal and run:

```bash
cd "Speech to text"
python test_stt.py
```

Choose one of the available modes:

1. Continuous listening.
2. Push-to-talk.

The first launch may take additional time because Faster-Whisper needs to load the selected model. The model may also need to be downloaded the first time it is used.

## Speech-to-Text Configuration

Speech recognition settings can be changed in:

`Speech to text/config.py`

Current settings:

| Setting | Default | Description |
|---|---:|---|
| `WHISPER_MODEL` | `base` | Whisper model size |
| `LANGUAGE` | `en` | Recognition language |
| `SAMPLE_RATE` | `16000` | Audio sample rate |
| `CHUNK_SIZE` | `1024` | Audio stream chunk size |
| `SILENCE_DURATION` | `1.2` | Silence duration before transcription |
| `ENERGY_THRESHOLD` | `0.012` | Basic speech-activity energy threshold |

Available model-size options documented in the configuration are `tiny`, `base`, `small`, and `medium`. Larger models generally require more resources.

## Technologies Used

- **Python** — Main programming language.
- **PyQt6** — Desktop graphical user interface.
- **Faster-Whisper** — Speech recognition and transcription.
- **SoundDevice** — Microphone audio capture.
- **NumPy** — Audio-array processing.
- **Pynput** — Keyboard event handling.
- **JSON / CSV** — UI state and dataset storage.

## Current Limitations

- Speech-to-text currently supports English only.
- The speech-to-text module runs independently from the desktop UI.
- The UI contains demonstration content and simulated plugin behavior.
- A complete AI response/conversation backend is not included in the current implementation.
- Dataset training, intent prediction, and evaluation are not yet exposed through a documented application workflow.
- Audio-device availability and permissions depend on the host operating system.

## Future Improvements

Potential next steps for the project include:

- Integrating speech recognition directly into the XERO desktop interface.
- Adding an AI conversation and response-generation backend.
- Connecting intent classification to the provided datasets.
- Implementing real plugin integrations.
- Adding text-to-speech for spoken assistant responses.
- Expanding language support.
- Adding tests and a dependency file such as `requirements.txt`.

## Dataset Reference

Hugging Face intent-classification dataset:

https://huggingface.co/datasets/Nikhil1581/intent-classification-100k

## Author

**Muhammad Iqbal**
**Obaid Ur Rehman**
**Furqan Haider**

GitHub: [obaidBangashDev](https://github.com/obaidBangashDev)

Replace this field with your name or GitHub profile before publishing.

---

*XERO – A Friendly AI Assistant*
