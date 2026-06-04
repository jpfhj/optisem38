import subprocess
import sys
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time

proceso = None

def iniciar():
    global proceso
    if proceso:
        proceso.terminate()
    proceso = subprocess.Popen([sys.executable, "semaforos_gui.py"])

class Handler(FileSystemEventHandler):
    def on_modified(self, event):
        if event.src_path.endswith("semaforos_gui.py"):
            print("🔄 Cambio detectado — reiniciando...")
            iniciar()

if __name__ == "__main__":
    iniciar()
    observer = Observer()
    observer.schedule(Handler(), path=".", recursive=False)
    observer.start()
    print("👀 Watching semaforos_gui.py — guarda con Ctrl+S para recargar")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        if proceso:
            proceso.terminate()
    observer.join()