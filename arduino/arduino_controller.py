
import serial
import serial.tools.list_ports
import time

class ArduinoController:
    def __init__(self, baudrate=9600):
        self.ser = None
        self.baudrate = baudrate
        self.port = None

    def find_port(self):
        """Auto-detect Arduino port."""
        ports = list(serial.tools.list_ports.comports())
        for p in ports:
            # Common Arduino identifiers
            if "Arduino" in p.description or "CH340" in p.description:
                return p.device
        # Fallback to first available port if any
        if ports:
            return ports[0].device
        return None

    def connect(self):
        if self.ser and self.ser.is_open:
            return True
            
        self.port = self.find_port()
        if not self.port:
            print("❌ No Arduino port found.")
            return False
            
        try:
            self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
            time.sleep(2) # Wait for Arduino to reset
            print(f"✅ Connected to Arduino on {self.port}")
            return True
        except Exception as e:
            print(f"❌ Error connecting to Arduino: {e}")
            return False

    def send_command(self, cmd):
        """Send command to Arduino. '1' for Alert ON, '0' for Alert OFF."""
        if self.connect():
            try:
                self.ser.write(cmd.encode())
                return True
            except Exception as e:
                print(f"❌ Error sending command: {e}")
                return False
        return False

    def turn_on_alert(self):
        return self.send_command('1')

    def turn_off_alert(self):
        return self.send_command('0')

    def disconnect(self):
        if self.ser and self.ser.is_open:
            self.turn_off_alert()
            self.ser.close()
            self.ser = None
            print("🔌 Arduino disconnected safely.")
            return True
        return False

# Singleton
arduino = ArduinoController()
