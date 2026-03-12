
import sys
import time

class Progress:
    @staticmethod
    def countdown_with_spinner(text: str = "", timeout: int = 5):
        spinner = ['|', '/', '-', '\\']
        for i in range(timeout, 0, -1):
            for frame in spinner:
                sys.stdout.write(f"\r⏳ {text} {i:2d}s {frame}")
                sys.stdout.flush()
                time.sleep(0.2)  # controls speed
        sys.stdout.write(f"\r\n")