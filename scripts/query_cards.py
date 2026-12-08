import psycopg
from getpass import getpass

password = getpass("Enter your database password: ")

searched_Pokemon = input("Enter the name of the Pokemon you want to search for: ")

with psycopg.connect(
    host="localhost",
    dbname="pokecollector",
    user="poke_user",
    password=password) as conn:

    with conn.cursor() as cur:
        cur.execute("""select cards.name, cards.card_number, sets.name, sets.language_code, cards.rarity from cards inner join sets on cards.set_id = sets.set_id where cards.name = %s""",(searched_Pokemon,))
        rows = cur.fetchall()
        for row in rows:
            print(f"Name: {row[0]}\nCard number: {row[1]}\nSet: {row[2]}\nLanguage: {row[3]}\nRarity: {row[4]}")