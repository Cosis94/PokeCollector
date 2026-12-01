import psycopg
from getpass import getpass

password = getpass("Enter your database password: ")

with psycopg.connect(
    host="localhost",
    port=5432,
    dbname="pokecollector",
    user="poke_user",
    password=password
) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT current_database(), current_user;")
        result = cur.fetchone()
        print("Database:", result[0])
        print("User:", result[1])
        print("Status:", conn.info.status.name)
