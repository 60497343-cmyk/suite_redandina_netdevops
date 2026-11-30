import os
from pathlib import Path
from dotenv import load_dotenv
from netmiko import ConnectHandler

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
USUARIO = os.getenv("SSH_USER")
CLAVE = os.getenv("SSH_PASS")

ROUTERS = [
    {"id": 1, "hostname": "RTR-CORE-HUARAZ",   "ip": "192.168.1.1", "sede": "Huaraz"},
    {"id": 2, "hostname": "RTR-SUC-CARAZ",     "ip": "192.168.1.2", "sede": "Caraz"},
    {"id": 3, "hostname": "RTR-SUC-CARHUAZ",   "ip": "192.168.1.3", "sede": "Carhuaz"},
    {"id": 4, "hostname": "RTR-SUC-YUNGAY",    "ip": "192.168.1.4", "sede": "Yungay"},
    {"id": 5, "hostname": "RTR-SUC-CHIMBOTE",  "ip": "192.168.1.5", "sede": "Chimbote"},
]

LOOPBACKS = [
    {"numero": 10, "servicio": "Gestion"},
    {"numero": 20, "servicio": "Clientes"},
    {"numero": 30, "servicio": "Servicios"},
]

for r in ROUTERS:
    comandos = []
    for lo in LOOPBACKS:
        n = lo["numero"]
        comandos += [
            f"interface Loopback{n}",
            f"description {lo['servicio']} - Sede {r['sede']}",
            f"ip address 10.{r['id']}.{n}.1 255.255.255.255",
            "no shutdown",
            "exit",
        ]
    comandos += [
        "router ospf 1",
        "network 192.168.1.0 0.0.0.255 area 0",
    ]
    for lo in LOOPBACKS:
        comandos.append(f"network 10.{r['id']}.{lo['numero']}.1 0.0.0.0 area 0")

    dispositivo = {
        "device_type": "cisco_ios",
        "host": r["ip"],
        "username": USUARIO,
        "password": CLAVE,
    }
    try:
        print(f"[+] Conectando a {r['hostname']} ({r['ip']})...")
        with ConnectHandler(**dispositivo) as conexion:
            conexion.send_config_set(comandos)
            conexion.save_config()
        print(f"[OK] {r['hostname']} configurado")
    except Exception as e:
        print(f"[ERROR] {r['hostname']}: {e}")
