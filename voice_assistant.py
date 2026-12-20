import pyttsx3
import threading
import queue
import time


class VoiceAssistant:

    def __init__(self):

        self.speech_queue = queue.Queue()

        self.last_status = None

        # Reminder schedule: every 10 minutes
        self.next_reminder = time.monotonic() + 600

        self.voice_thread = threading.Thread(
            target=self.voice_worker,
            daemon=True
        ) 

        self.voice_thread.start()


    def voice_worker(self):

        while True:

            message = self.speech_queue.get()

            if message is None:
                break

            try:
                engine = pyttsx3.init('sapi5')

                engine.say(message)
                engine.runAndWait()

                engine.stop()
                del engine

            except Exception as e:
                print("Voice Error:", e)


    def update_status(self, current_status):

        current_time = time.monotonic()

        # Announce when condition changes
        if current_status != self.last_status:

            self.speech_queue.put(
                f"AERIS alert. Current condition is {current_status.replace('_', ' ').lower()}."
            )

            self.last_status = current_status

        # Announce current condition every 10 minutes
        elif current_time >= self.next_reminder:

            self.speech_queue.put(
                f"AERIS reminder. Current condition is {current_status.replace('_', ' ').lower()}."
            )

        # Keep reminder schedule fixed
        if current_time >= self.next_reminder:

            while self.next_reminder <= current_time:
                self.next_reminder += 600