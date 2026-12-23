from multiprocessing.dummy import connection

import requests
import psycopg
from getpass import getpass

BASE_URL = "https://api.tcgdex.net/v2"

def enrich_card(connection, language, card_id):

    # Extract
    card_details = fetch_data(language, f"cards/{card_id}")

    # Validate
    raw_set = card_details.get("set")

    if not raw_set:
        raise ValueError("Missing set information in card details")

    # Transform
    set_data = transform_set(raw_set, language)
    card_data = transform_card(card_details)

    # Load
    with connection.transaction():
        with connection.cursor() as cursor:
            set_id = upsert_set(cursor, set_data)
            upsert_card(cursor, set_id, card_data)

    print(f"Card: {card_data[0]}")
    print(f"Card number: {card_data[1]}")
    print(f"Rarity: {card_data[2]}")
    print("Enrichment successful")





def import_set(connection, language, set_code):

    # Extract
    raw_data = fetch_data(language, f"sets/{set_code}")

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
                upsert_card(cursor, set_id, card_data)
            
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

    #card_numbers = [x.get("id") for x in data.get("cards", {})]

    result = (
        data["id"],
        data["name"],
        language,
        official_count
    )
    

    return result#, card_numbers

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



def set_query(cursor):

    query = """
        select count(*) from sets;
    """

    cursor.execute(query)

    count_set = cursor.fetchone()[0]

    return count_set


def main():

    # Configuration
    import_config = {
        "de": ["base1", "sv03.5", "invalid_set", "sv01"],
        "en": ["base1", "sv03.5", "invalid_set", "sv01"]
    }

    # Error tracking
    failed_set_codes = []
    failed_card_ids = []

    # Import statistics
    total_sets_requested = sum(
        len(set_codes)
        for set_codes in import_config.values()
    )

    total_cards_processed = 0

    # Enrichment statistics
    total_cards_requested = 0
    total_cards_enriched = 0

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

            # ==========================================
            # Phase 1: Set Import
            # ==========================================

            print("\n=== Set Import ===")

            for language, set_codes in import_config.items():
                for set_code in set_codes:
                    try:
                        total_cards_processed += import_set(connection, language, set_code)

                    except requests.HTTPError as error:
                        if (error.response is not None and error.response.status_code == 404):
                            print(f"Set not found: {language}/{set_code}")
                            failed_set_codes.append((language, set_code))
                            continue
                        else:
                            raise

                    except (ValueError, KeyError) as error:
                        print(f"Invalid data in {language}/{set_code}: {error}")
                        failed_set_codes.append((language, set_code))
                        continue

                    except psycopg.IntegrityError as error:
                        print(f"Integrity error in {language}/{set_code}: {error}")
                        failed_set_codes.append((language, set_code))
                        continue

            # ==========================================
            # Phase 2: Card Enrichment
            # ==========================================

            print("\n=== Card Enrichment ===")

            enrichment_language = "de"
            enrichment_set_code = "base1"

            if (enrichment_set_code in import_config.get(enrichment_language, []) and (enrichment_language, enrichment_set_code) not in failed_set_codes):
                raw_data = fetch_data(enrichment_language, f"sets/{enrichment_set_code}")

                card_ids = [card["id"] for card in raw_data["cards"][:3]]
                total_cards_requested = len(card_ids)

                for card_id in card_ids:
                    try:
                        enrich_card(connection, enrichment_language, failed_card_ids)
                        total_cards_enriched += 1

                    except requests.HTTPError as error:
                        if (error.response is not None and error.response.status_code == 404):
                            print(f"Card not found: {card_id}")
                            failed_card_ids.append((enrichment_language, card_id))
                            continue
                        else:
                            raise

                    except (ValueError, KeyError) as error:
                        print(f"Invalid card data in {card_id}: {error}")
                        failed_card_ids.append((enrichment_language, card_id))
                        continue

                    except psycopg.IntegrityError as error:
                        print(f"Integrity error in {card_id}: {error}")
                        failed_card_ids.append((enrichment_language, card_id))
                        continue
            else:
                print("Enrichment skipped: Required set was not successfully imported")

            # ==========================================
            # Phase 3: Database Statistics
            # ==========================================

            with connection.cursor() as cursor:
                total_sets_in_database = set_query(cursor)

        # ==============================================
        # Phase 4: Final Summary
        # ==============================================

        total_sets_successful = (
            total_sets_requested - len(failed_set_codes)
        )

        print("\n=== Import Summary ===")
        print(f"Total sets requested: {total_sets_requested}")
        print(f"Successful sets: {total_sets_successful}")
        print(f"Failed sets: {len(failed_set_codes)}")
        print(f"Total cards processed: {total_cards_processed}")

        print("\n=== Enrichment Summary ===")
        print(f"Cards requested: {total_cards_requested}")
        print(f"Cards enriched: {total_cards_enriched}")
        print(f"Failed cards: {len(failed_card_ids)}")

        print("\n=== Database Statistics ===")
        print(f"Total sets in database: {total_sets_in_database}")

        if failed_set_codes:

            print("\nFailed set codes:")

            for language, set_code in failed_set_codes:
                print(f"    {language}: {set_code}")

        if failed_card_ids:

            print("\nFailed card IDs:")

            for language, card_id in failed_card_ids:
                print(f"    {language}: {card_id}")

    # ==============================================
    # Global Error Handling
    # ==============================================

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






