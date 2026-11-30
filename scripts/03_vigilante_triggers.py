import os
import re
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from netmiko import ConnectHandler, NetmikoTimeoutException, NetmikoAuthenticationException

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
INTERFACES_VIGILADAS = ("FastEthernet0/1", "Loopback10", "Loopback20", "Loopback30")
RONDAS = 3
ESPERA = 15

(BASE / "logs").mkdir(exist_ok=True)
ARCHIVO_LOG = str(BASE / "logs" / "auditoria_noc.log")


def registrar(mensaje):
    marca = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = f"{marca} | {mensaje}"
    print(linea)
    with open(ARCHIVO_LOG, "a") as f:
        f.write(linea + "\n")


def interfaces_caidas(salida):
    caidas = []
    patron = r"^(\S+)\s+\S+\s+\w+\s+\w+\s+(administratively down|up|down)\s+(up|down)"
    for linea in salida.splitlines():
        m = re.match(patron, linea)
        if m:
            nombre, estado, protocolo = m.groups()
            if nombre in INTERFACES_VIGILADAS and (estado != "up" or protocolo != "up"):
                caidas.append((nombre, estado))
    return caidas


def contar_vecinos(salida):
    total = 0
    for linea in salida.splitlines():
        if re.match(r"^\d+\.\d+\.\d+\.\d+\s+", linea) and ("FULL" in linea or "2WAY" in linea):
            total += 1
    return total


for ronda in range(1, RONDAS + 1):
    print(f"\n===== RONDA {ronda} de {RONDAS} =====")
    for r in ROUTERS:
        dispositivo = {
            "device_type": "cisco_ios",
            "host": r["ip"],
            "username": USUARIO,
            "password": CLAVE,
            "conn_timeout": 10,
        }
        try:
            with ConnectHandler(**dispositivo) as con:
                salida = con.send_command("show ip interface brief")
                # Trigger 1: autorreparacion de interfaces
                for nombre, estado in interfaces_caidas(salida):
                    con.send_config_set([f"interface {nombre}", "no shutdown"])
                    registrar(f"REPARACION | {r['hostname']} | {nombre} estaba {estado} -> no shutdown aplicado")
                # Trigger 2: vecinos OSPF en el CORE
                if r["hostname"] == "RTR-CORE-HUARAZ":
                    vecinos = contar_vecinos(con.send_command("show ip ospf neighbor"))
                    if vecinos < 4:
                        registrar(f"ALERTA CRITICA OSPF | {r['hostname']} solo tiene {vecinos} de 4 vecinos")
                    else:
                        print(f"[OK] {r['hostname']} tiene {vecinos} vecinos OSPF")
            print(f"[OK] {r['hostname']} auditado")
        except NetmikoTimeoutException:
            registrar(f"CAIDA | {r['hostname']} ({r['ip']}) inalcanzable: timeout SSH")
        except NetmikoAuthenticationException:
            registrar(f"CAIDA | {r['hostname']} ({r['ip']}) fallo de autenticacion")
        except Exception as e:
            registrar(f"CAIDA | {r['hostname']} ({r['ip']}) error: {e}")
    if ronda < RONDAS:
        time.sleep(ESPERA)

print("\nAuditoria finalizada.")
