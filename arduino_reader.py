import serial
import serial.tools.list_ports
import threading
import time

ARDUINO_ANAHTAR_KELIMELER = (
    "arduino", "ch340", "ch341", "cp210", "ftdi", "usb serial",
    "usb-serial", "ttyusb", "ttyacm", "usbmodem", "usbserial"
)


def portlari_tara() -> list[dict]:
    """Sistemdeki tum seri portlari tarar ve Arduino olasiligina gore siralar."""
    sonuclar = []
    for p in serial.tools.list_ports.comports():
        cihaz = p.device or ""
        aciklama = (p.description or "").lower()
        uretici = (p.manufacturer or "").lower()
        hwid = (p.hwid or "").lower()
        birlesik = f"{cihaz.lower()} {aciklama} {uretici} {hwid}"

        # Sanal/dahili ttyS portlarini dusuk oncelige at
        if cihaz.startswith("/dev/ttyS"):
            skor = 0
        elif any(k in birlesik for k in ARDUINO_ANAHTAR_KELIMELER):
            skor = 10
        elif "usb" in birlesik or "acm" in birlesik or cihaz.upper().startswith("COM"):
            skor = 5
        else:
            skor = 1

        sonuclar.append({
            "port": cihaz,
            "aciklama": p.description or "Seri Port",
            "skor": skor,
        })

    sonuclar.sort(key=lambda x: (-x["skor"], x["port"]))
    return sonuclar


def otomatik_port_bul() -> str | None:
    """En olasi Arduino portunu dondurur; hic uygun port yoksa None."""
    portlar = portlari_tara()
    uygunlar = [p for p in portlar if p["skor"] > 0]
    if uygunlar:
        return uygunlar[0]["port"]
    return None


class ArduinoReader:
    def __init__(self, port: str = "auto", baudrate: int = 115200):
        self.roll = 0.0
        self.pitch = 0.0
        self.running = False
        self.ser = None
        self.thread = None
        self.baudrate = baudrate
        self.istenen_port = port
        self.aktif_port: str | None = None
        self.baglan(port)

    def baglan(self, port: str | None = None) -> bool:
        self.stop()
        if port is not None:
            self.istenen_port = port

        hedef_port = otomatik_port_bul() if (not self.istenen_port or self.istenen_port == "auto") else self.istenen_port
        if not hedef_port:
            self.aktif_port = None
            return False

        try:
            self.ser = serial.Serial(hedef_port, self.baudrate, timeout=1)
            self.aktif_port = hedef_port
            self.running = True
            self.thread = threading.Thread(target=self._read_serial, daemon=True)
            self.thread.start()
            print(f"[BAĞLANDI] Arduino {hedef_port} üzerinden okunuyor.")
            return True
        except Exception as e:
            self.aktif_port = None
            self.running = False
            print(f"[BİLGİ] Arduino ({hedef_port}) bağlanamadı: {e}. Klavye kontrolü aktif.")
            return False

    def _read_serial(self):
        ser = self.ser
        if ser is None:
            return
        while self.running:
            try:
                if ser.in_waiting > 0:
                    line = ser.readline().decode("utf-8", errors="ignore").strip()
                    if "," in line:
                        r, p = line.split(",", 1)
                        self.roll = float(r)
                        self.pitch = float(p)
            except (serial.SerialException, OSError):
                self.running = False
                self.aktif_port = None
                break
            except (ValueError, UnicodeDecodeError):
                pass
            time.sleep(0.01)

    def stop(self):
        self.running = False
        if self.thread is not None and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        if self.ser is not None:
            try:
                self.ser.close()
            except Exception:
                pass
            self.ser = None
