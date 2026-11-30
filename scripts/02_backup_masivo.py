import os
from datetime import date
from pathlib import Path
from dotenv import load_dotenv
from netmiko import ConnectHandler

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
USUARIO = os.getenv("SSH_USER")
CLAVE = os.getenv("SSH_PASS")

ROUTERS = [
    {"hostname": "RTR-CORE-HUARAZ",   "ip": "192.168.1.1"},
    {"hostname": "RTR-SUC-CARAZ",     "ip": "192.168.1.2"},
    {"hostname": "RTR-SUC-CARHUAZ",   "ip": "192.168.1.3"},
    {"hostname": "RTR-SUC-YUNGAY",    "ip": "192.168.1.4"},
    {"hostname": "RTR-SUC-CHIMBOTE",  "ip": "192.168.1.5"},
]

carpeta = BASE / "backups"
carpeta.mkdir(exist_ok=True)
fecha = date.today().isoformat()

for r in ROUTERS:
    dispositivo = {
        "device_type": "cisco_ios",
        "host": r["ip"],
        "username": USUARIO,
        "password": CLAVE,
    }
    try:
        with ConnectHandler(**dispositivo) as conexion:
            running = conexion.send_command("show running-config")
            rutas = conexion.send_command("show ip route")
        (carpeta / f"running_{r['hostname']}_{fecha}.txt").write_text(running)
        (carpeta / f"rutas_{r['hostname']}_{fecha}.txt").write_text(rutas)
        print(f"[OK] Respaldo de {r['hostname']}")
    except Exception as e:
        print(f"[ERROR] {r['hostname']}: {e}")
