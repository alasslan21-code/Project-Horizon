import serial
import threading
import time

class ArduinoReader:
    def __init__(self, port='/dev/ttyUSB0', baudrate=115200):
        self.roll = 0.0
        self.pitch = 0.0
        self.running = False
        try:
            self.ser = serial.Serial(port, baudrate, timeout=1)
            self.running = True
            self.thread = threading.Thread(target=self._read_serial, daemon=True)
            self.thread.start()
            print(f"[BAĞLANDI] Arduino {port} üzerinden okunuyor.")
        except Exception as e:
            print(f"[HATA] Arduino'ya bağlanılamadı: {e}. Simülasyon verisi kullanılacak.")

    def _read_serial(self):
        while self.running:
            if self.ser.in_waiting > 0:
                try:
                    line = self.ser.readline().decode('utf-8').strip()
                    if ',' in line:
                        r, p = line.split(',')
                        self.roll = float(r)
                        self.pitch = float(p)
                except:
                    pass
            time.sleep(0.01)

    def stop(self):
        self.running = False
        if hasattr(self, 'ser'):
            self.ser.close()
