# config.py

WHISPER_MODEL = "base"          # Options: tiny, base, small, medium
LANGUAGE = "en"                 # English only for now

SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
SILENCE_DURATION = 1.2
ENERGY_THRESHOLD = 0.012