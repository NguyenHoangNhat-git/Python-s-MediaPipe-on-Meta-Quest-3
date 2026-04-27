import socket
import threading

class QuestNetworkBridge:
    def __init__(self, listen_port=5006, send_port=5007):
        self.telemetry = {
            "L": {"pos": [0,0,0], "pinch": 0, "is_pinch": 0, "point": 0, "grab": 0, "is_grab": 0},
            "R": {"pos": [0,0,0], "pinch": 0, "is_pinch": 0, "point": 0, "grab": 0, "is_grab": 0}
        }
        self.listen_addr = ("127.0.0.1", listen_port)
        self.send_addr = ("127.0.0.1", send_port)
        self.send_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def _listen(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(self.listen_addr)
        while True:
            try:
                data, _ = sock.recvfrom(1024)
                parts = data.decode().split(":")
                if len(parts) >= 7:
                    label = parts[0].strip()
                    if label in self.telemetry:
                        self.telemetry[label] = {
                            "pos": [float(x) for x in parts[1].split(",")],
                            "pinch": float(parts[2]),
                            "is_pinch": int(parts[3]),
                            "point": int(parts[4]),
                            "grab": float(parts[5]),
                            "is_grab": int(parts[6])
                        }
            except: continue

    def start(self):
        threading.Thread(target=self._listen, daemon=True).start()

    def send_to_unity(self, msg):
        try:
            self.send_sock.sendto(msg.encode(), self.send_addr)
        except Exception as e:
            print(f"Network error: {e}")