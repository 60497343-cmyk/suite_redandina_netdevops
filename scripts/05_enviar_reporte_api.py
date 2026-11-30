import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")

API_URL = os.getenv("API_URL")
API_TOKEN = os.getenv("API_TOKEN")
ARCHIVO_JSON = BASE / "datos" / "inventario_regional.json"

with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
    datos = json.load(f)

cabeceras = {
    "Authorization": API_TOKEN,
    "Content-Type": "application/json",
}

try:
    respuesta = requests.post(API_URL, json=datos, headers=cabeceras, timeout=15)
    print(f"Codigo de respuesta: {respuesta.status_code}")
    if respuesta.status_code == 200:
        eco = respuesta.json()
        print(f"[OK] Reporte enviado a {API_URL}")
        print(f"Cabecera Authorization recibida por la API: {eco['headers'].get('Authorization')}")
        print(f"Routers recibidos en el body: {len(eco['json']['inventario'])}")
    else:
        print(f"[ERROR] La API respondio con codigo {respuesta.status_code}")
except requests.exceptions.RequestException as e:
    print(f"[ERROR] No se pudo enviar el reporte: {e}")
