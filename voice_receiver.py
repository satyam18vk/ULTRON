import tkinter as tk
from tkinter import scrolledtext
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import queue
import speech_recognition as sr

HOST = "0.0.0.0"
PORT = 5000

audio_queue = queue.Queue()
display_queue = queue.Queue()

class AudioHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/audio":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        audio = self.rfile.read(length)

        if audio:
            audio_queue.put(audio)

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Audio received")

    def log_message(self, format, *args):
        pass

def recognize_audio():
    recognizer = sr.Recognizer()

    while True:
        audio = audio_queue.get()

        try:
            sound = sr.AudioData(audio, 16000, 2)
            text = recognizer.recognize_google(sound)
            display_queue.put(text)

        except sr.UnknownValueError:
            display_queue.put("[Speech not understood]")

        except Exception as error:
            display_queue.put("[Recognition error: " + str(error) + "]")

def start_server():
    server = HTTPServer((HOST, PORT), AudioHandler)
    display_queue.put("Audio receiver started on port 5000")
    server.serve_forever()

root = tk.Tk()
root.title("ULTRON - Live Voice Recognition")
root.geometry("800x500")
root.configure(bg="#101827")

tk.Label(
    root,
    text="ULTRON",
    font=("Arial", 28, "bold"),
    fg="#00D9FF",
    bg="#101827"
).pack(pady=15)

tk.Label(
    root,
    text="LIVE VOICE RECOGNITION",
    font=("Arial", 13),
    fg="white",
    bg="#101827"
).pack()

status = tk.Label(
    root,
    text="Starting receiver...",
    font=("Arial", 12),
    fg="#00FF88",
    bg="#101827"
)
status.pack(pady=15)

output = scrolledtext.ScrolledText(
    root,
    font=("Arial", 16),
    bg="#182536",
    fg="white",
    wrap="word"
)
output.pack(fill="both", expand=True, padx=20, pady=15)

def update_display():
    while not display_queue.empty():
        message = display_queue.get()
        output.insert("end", message + "\n")
        output.see("end")
        status.config(text="Receiver running")

    root.after(200, update_display)

threading.Thread(target=start_server, daemon=True).start()
threading.Thread(target=recognize_audio, daemon=True).start()

update_display()
root.mainloop()