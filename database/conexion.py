"""Conexión centralizada a MySQL.

Las credenciales NO se escriben en el código (no se suben a GitHub).
Se leen de variables de entorno; si no existen se usan valores por defecto.

    PowerShell:  $env:SGA_CLAVE = "mi_clave"
    CMD:         set SGA_CLAVE=mi_clave
    Linux/Mac:   export SGA_CLAVE=mi_clave
"""

import os

import mysql.connector
from mysql.connector import Error


def obtener_config() -> dict:
    """Arma la configuración leyendo las variables de entorno."""
    return {
        "host": os.getenv("SGA_HOST", "localhost"),
        "port": int(os.getenv("SGA_PUERTO", "3306")),
        "user": os.getenv("SGA_USUARIO", "root"),
        "password": os.getenv("SGA_CLAVE", ""),
        "database": os.getenv("SGA_BD", "sga_universidad"),
        "charset": "utf8mb4",
    }


def obtener_conexion():
    """Retorna una conexión abierta o lanza ConnectionError con un mensaje claro."""
    try:
        return mysql.connector.connect(**obtener_config())
    except Error as e:
        raise ConnectionError(f"No se pudo conectar a MySQL: {e}") from e
