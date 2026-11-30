# Suite Red-Andina NetDevOps

Automatizacion de la red troncal de Red-Andina Telecom (region Ancash) con Python y Netmiko.

## Topologia
1 router Core y 4 routers de sucursales (Cisco IOS) conectados a un switch en GNS3 (red 192.168.1.0/24), mas un nodo de automatizacion Linux (contenedor Docker, 192.168.1.100) con salida a Internet por un nodo NAT.

| Router | Sede | IP de gestion (Fa0/1) |
| --- | --- | --- |
| RTR-CORE-HUARAZ | Huaraz | 192.168.1.1 |
| RTR-SUC-CARAZ | Caraz | 192.168.1.2 |
| RTR-SUC-CARHUAZ | Carhuaz | 192.168.1.3 |
| RTR-SUC-YUNGAY | Yungay | 192.168.1.4 |
| RTR-SUC-CHIMBOTE | Chimbote | 192.168.1.5 |

Cada router tiene Loopback10 (Gestion) = 10.ID.10.1, Loopback20 (Clientes) = 10.ID.20.1 y Loopback30 (Servicios) = 10.ID.30.1, todas /32, donde ID es el numero de sede (1 a 5).

## Preparacion
1. Copiar `.env.example` a `.env` y completar los valores (usuario SSH, clave SSH, token y URL de la API). El archivo `.env` no se sube a GitHub.
2. En el contenedor se usa Python 3.9 de Miniconda en `/opt/miniconda/bin/python`, con las librerias `netmiko`, `requests` y `python-dotenv` y `paramiko==2.12.0` (las versiones nuevas de Paramiko no se conectan a los routers antiguos).
3. Ejecutar siempre los scripts desde la carpeta del proyecto: `cd /root/suite_redandina_netdevops`

## Ejecucion de los scripts
- `/opt/miniconda/bin/python scripts/01_aprovisionar_red.py` crea las Loopbacks y configura OSPF
- `/opt/miniconda/bin/python scripts/02_backup_masivo.py` guarda los respaldos en backups/
- `/opt/miniconda/bin/python scripts/03_vigilante_triggers.py` monitorea, autorrepara y registra en logs/auditoria_noc.log
- `/opt/miniconda/bin/python scripts/04_etl_inventario.py` convierte el inventario XML a JSON
- `/opt/miniconda/bin/python scripts/05_enviar_reporte_api.py` envia el JSON a la API

## Seguridad
Las credenciales y el token se leen del archivo `.env` (ignorado por Git). No hay contrasenas en el codigo ni en este README.
