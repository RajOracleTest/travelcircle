import os
from contextlib import contextmanager

import mysql.connector


def db_config():
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "database": os.getenv("MYSQL_DATABASE", "travel_circle"),
        "user": os.getenv("MYSQL_USER", "travel_circle_user"),
        "password": os.getenv("MYSQL_PASSWORD", "travel_circle_pass"),
    }


@contextmanager
def get_connection():
    connection = mysql.connector.connect(**db_config())
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def rows(cursor):
    return cursor.fetchall()
