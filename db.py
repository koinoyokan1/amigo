import psycopg2
import time


DB_CONFIG = {
    "host": "postgres",
    "database": "furnishing_db",
    "user": "postgres",
    "password": "postgres"
}


def get_connection():

    while True:

        try:
            return psycopg2.connect(**DB_CONFIG)

        except Exception as e:

            print("Waiting for postgres...")
            print(e)

            time.sleep(2)