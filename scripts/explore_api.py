import requests

#url = "https://api.tcgdex.net/v2/de/sets/base1"
url = "https://api.tcgdex.net/v2/de/cards/base1-3"
#url = "https://api.tcgdex.net/v2/de/cards/sv03.5-092"
#url = "https://api.tcgdex.net/v2/de/sets"
#url = "https://api.tcgdex.net/v2/de/sets/30th"
#url = "https://api.tcgdex.net/v2/de/sets/does-not-exist"

response = requests.get(url, timeout=30)
response.raise_for_status()  # Raises an HTTPError if the response was unsuccessful
data = response.json()

print(data)  # Print the keys of the JSON response to understand its structure

# print(response.status_code)
# print(response.url)
# print(type(response))
# print(response.headers)
# print(response.text[:300])
# print(type(data))
# print(len(data))
# print(data["cardCount"]["official"])
# print(data) #print(card_2.get("rarity", "Unknown")) 
# [print(unzip.get("rarity", "Unknown")) for unzip in data["cards"]]
# [print(f"{unzip["localId"]}: {unzip['name']}") for unzip in data["cards"]]
# [print(unzip) for unzip in data["cards"]]


### Aufgaben
#print(len(data)) #166 sets
#print(data[0]["name"]) #first set name "Grundset"
#[print(f"{unzip["name"]}: {unzip['id']}") for unzip in data[:10]] #print first 10 sets with name and id
#[print(f"{unzip["name"]}: {unzip['id']} has {unzip['cardCount']['total']} cards") for unzip in data if unzip["cardCount"]["total"] > 100] #Alle Sets mit mehr als 100 offiziellen Karten
#print(f"Total number of cards across all sets: {sum(unzip['cardCount']['total'] for unzip in data)}")


# print(len(data))                                                #Anzahl der Karten in der API-Antwort.
# print(sum(1 for x in data if x.get("symbol") is not None))      #Anzahl der Karten mit Bildadresse.
# print(sum(1 for x in data if x.get("symbol") is None))          #Anzahl der Karten ohne Bildadresse.
