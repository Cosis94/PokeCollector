CREATE TABLE sets (
    set_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    set_code TEXT NOT NULL,
    name VARCHAR(150) NOT NULL,
    language_code VARCHAR(2) NOT NULL,
    total_cards INTEGER CHECK (total_cards >= 0),
    UNIQUE (set_code, language_code)
);

CREATE TABLE cards (
    card_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    set_id INTEGER NOT NULL REFERENCES sets(set_id) ON DELETE CASCADE,
    card_number TEXT NOT NULL,
    name VARCHAR(150) NOT NULL,
    rarity VARCHAR(50),
    image_url TEXT,
    UNIQUE (set_id, card_number)
);