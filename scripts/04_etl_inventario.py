import json
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ARCHIVO_XML = BASE / "datos" / "inventario_regional.xml"
ARCHIVO_JSON = BASE / "datos" / "inventario_regional.json"
LOOPBACKS_REQUERIDAS = 3

arbol = ET.parse(ARCHIVO_XML)
raiz = arbol.getroot()

routers = []
errores = 0

for nodo in raiz.findall("router"):
    hostname = nodo.findtext("hostname")
    total = int(nodo.findtext("total_loopbacks", default="0"))
    if total != LOOPBACKS_REQUERIDAS:
        print(f"[ERROR] {hostname} tiene {total} loopbacks (se esperaban {LOOPBACKS_REQUERIDAS})")
        errores += 1
        continue
    print(f"[OK] {hostname} valido con {total} loopbacks")
    routers.append({
        "hostname": hostname,
        "ip_gestion": nodo.findtext("ip_gestion"),
        "sede": nodo.findtext("sede"),
        "modelo": nodo.findtext("modelo"),
        "total_loopbacks": total,
    })

datos = {"inventario": routers}

with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
    json.dump(datos, f, indent=4, ensure_ascii=False)

print(f"\nJSON generado: {ARCHIVO_JSON.name} ({len(routers)} routers, {errores} con errores)")
