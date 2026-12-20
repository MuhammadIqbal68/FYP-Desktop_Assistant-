## test_stt.py

from stt_engine import SpeechToText

def main():
    stt = SpeechToText()

    print("=" * 55)
    print("STEP 1 — Speech-to-Text (English Only)")
    print("=" * 55)
    print("\n1. Continuous Listening")
    print("2. Push-to-Talk (hold Space)")
    choice = input("\nChoose mode (1 or 2): ").strip()

    try:
        if choice == "1":
            stt.listen_continuous()
        elif choice == "2":
            stt.listen_push_to_talk()
        else:
            print("Invalid choice")
    except KeyboardInterrupt:
        print("\nStopped by user.")
        stt.stop()

if __name__ == "__main__":
    main()