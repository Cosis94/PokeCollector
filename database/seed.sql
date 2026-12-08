INSERT INTO sets (set_code, name, language_code, total_cards)
VALUES 
	('base1', 'Base Set', 'de', 102),
	('base1', 'Base Set', 'en', 102),
	('sv03.5','Pokémon 151','de', 165)


INSERT INTO cards (set_id, name, card_number, rarity)
VALUES  
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ), 'Glurak', '4', 'Holo Rare');

INSERT INTO cards (set_id, name, card_number, rarity)
VALUES 
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ),'Pikachu','58','Common'), 
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ),'Bisasam','44','Common'), 
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ),'Turtok','2','Holo Rare'), 
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ),'Bisaflor','15','Holo Rare');

