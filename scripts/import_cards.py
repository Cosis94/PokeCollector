import requests
import psycopg

from getpass import getpass

BASE_URL = "https://api.tcgdex.net/v2"


def import_set(connection, language, set_code):

    # Extract
    raw_data = fetch_data(
        language,
        f"sets/{set_code}"
    )

    # Transform
    set_data = transform_set(raw_data, language)

    raw_cards = raw_data["cards"]

    if not raw_cards:
        raise ValueError("No cards received from API")

    cards = [transform_card(card) for card in raw_cards]

    card_numbers = [card[1] for card in cards]

    if len(card_numbers) != len(set(card_numbers)):
        raise ValueError("Duplicate card numbers in API response")

    # Load
    with connection.transaction():

        with connection.cursor() as cursor:

            set_id = upsert_set(cursor, set_data)

            for card_data in cards:

                upsert_card(
                    cursor,
                    set_id,
                    card_data
                )

    print(f"Set: {set_data[1]}")
    print(f"Language: {language}")
    print(f"Cards processed: {len(cards)}")
    print("Import successful")

    return len(cards)


def fetch_data(language, endpoint):

    url = f"{BASE_URL}/{language}/{endpoint}"

    response = requests.get(url, timeout=30)

    response.raise_for_status()

    return response.json()

def upsert_set(cursor, set_data):

    query = """
        INSERT INTO sets (
            set_code,
            name,
            language_code,
            total_cards
        )
        VALUES (%s, %s, %s, %s)

        ON CONFLICT (set_code, language_code)
        DO UPDATE SET
            name = EXCLUDED.name,
            total_cards = COALESCE(
                EXCLUDED.total_cards,
                sets.total_cards
            )

        RETURNING set_id;
    """

    cursor.execute(query, set_data)

    set_id = cursor.fetchone()[0]

    return set_id

def upsert_card(cursor, set_id, card_data):

    query = """
        INSERT INTO cards (
            set_id,
            name,
            card_number,
            rarity,
            image_url
        )
        VALUES (%s, %s, %s, %s, %s)

        ON CONFLICT (set_id, card_number)
        DO UPDATE SET
            name = EXCLUDED.name,
            rarity = COALESCE(EXCLUDED.rarity, cards.rarity),
            image_url = COALESCE(EXCLUDED.image_url, cards.image_url);
    """

    cursor.execute(query, (set_id, *card_data))


def transform_set(data, language):

    official_count = data.get("cardCount", {}).get("official")

    if official_count == 0:
        official_count = None

    result = (
        data["id"],
        data["name"],
        language,
        official_count
    )

    return result

def transform_card(data):

    name = data.get("name")
    card_number = data.get("localId")
    rarity = data.get("rarity") or None
    image = data.get("image")

    # Validate required fields
    if not name or not name.strip():
        raise ValueError("Missing 'name' in data")

    if card_number is None or not str(card_number).strip():
        raise ValueError("Missing 'card number' in data")

    # Transform image URL
    image_url = f"{image}/high.webp" if image else None

    # Create result tuple
    result = (
        name,
        str(card_number),
        rarity,
        image_url
    )

    return result


def main():

    language = "de"
    set_code = "base1"

    password = getpass("Database password: ")

    try:

        with psycopg.connect(
            host="localhost",
            port=5432,
            dbname="pokecollector",
            user="poke_user",
            password=password,
            autocommit=True
        ) as connection:

            import_set(
                connection,
                language,
                set_code
            )

    except requests.RequestException as error:

        print(f"API error: {error}")
        raise SystemExit(1)

    except psycopg.Error as error:

        print(f"Database error: {error}")
        raise SystemExit(1)

    except (ValueError, KeyError) as error:

        print(f"Data validation error: {error}")
        raise SystemExit(1)


if __name__ == "__main__":

    main()



    # test_card = {
    #     "id": "example-025",
    #     "localId": "025",
    #     "name": "Pikachu",
    #     "image": "https://example.com/pikachu"}
    # transformed_set = transform_set(test_card, "en")
    # print(transformed_set)  # Output: ('example-025', 'Pikachu', 'en', None)