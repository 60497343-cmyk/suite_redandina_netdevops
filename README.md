# Suite Red-Andina NetDevOps

Automatizacion de la red troncal de Red-Andina Telecom (region Ancash) con Python y Netmiko.

## Topologia
1 router Core y 4 routers de sucursales conectados a un switch (red 192.168.1.0/24), mas un nodo de automatizacion Linux (192.168.1.100) con salida a Internet por NAT.

| Router | IP de gestion |
| --- | --- |
| RTR-CORE-HUARAZ | 192.168.1.1 |
| RTR-SUC-CARAZ | 192.168.1.2 |
| RTR-SUC-CARHUAZ | 192.168.1.3 |
| RTR-SUC-YUNGAY | 192.168.1.4 |
| RTR-SUC-CHIMBOTE | 192.168.1.5 |

## Preparacion
1. Copiar `.env.example` a `.env` y completar los valores.
2. Instalar dependencias: `pip install netmiko requests python-dotenv`

## Ejecucion de los scripts
- `python scripts/01_aprovisionar_red.py` crea las Loopbacks y configura OSPF
- `python scripts/02_backup_masivo.py` guarda los respaldos en backups/
- `python scripts/03_vigilante_triggers.py` monitorea, autorrepara y registra en logs/
- `python scripts/04_etl_inventario.py` convierte el inventario XML a JSON
- `python scripts/05_enviar_reporte_api.py` envia el JSON a la API
