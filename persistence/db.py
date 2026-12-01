import os
import mysql.connector
import time


def get_connection():

    last_error = None
    
    for attempt in range(30):
        try:
            return mysql.connector.connect(
                host=os.getenv('DB_HOST', 'localhost'),
                port=int(os.getenv('DB_PORT', 3306)),
                user=os.getenv('DB_USER', 'root'),
                password=os.getenv('DB_PASSWORD', ''),
                database=os.getenv('DB_NAME', 'Regalos'),
                connection_timeout=5,
            )

        except mysql.connector.Error as error:
            last_error = error
            time.sleep(2)

    raise last_error    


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