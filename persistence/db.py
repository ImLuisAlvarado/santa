import os
import mysql.connector
import time

#jodellavitanonhocapitouncazzo
def get_connection():
    config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", 3306)),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "Regalos"),
    }

    if os.getenv("DB_SSL", "false").lower() == "true":
        config["ssl_disabled"] = False
        config["ssl_verify_cert"] = True
        config["ssl_verify_identity"] = True
        ca = os.getenv("DB_SSL_CA")

        if ca:
            config["ssl_ca"] = ca
    else:
        config["ssl_disabled"] = False
        config["ssl_verify_cert"] = False
        config["ssl_verify_identity"] = False

    return mysql.connector.connect(**config)


def fetch_all(sql, params=None):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        return cur.fetchall()
    finally:
        conn.close()


def fetch_one(sql, params=None):
    rows = fetch_all(sql, params)
    return rows[0] if rows else None


def execute(sql, params=None):
    """Ejecuta INSERT/UPDATE/DELETE y devuelve el ultimo id insertado."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params or ())
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()