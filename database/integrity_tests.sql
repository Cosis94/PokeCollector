INSERT INTO sets (set_code,name,language_code,total_cards)
VALUES 
	('base1','Base Set','de',102);

insert into cards (set_id, name, card_number, rarity)
values 
	(-1, 'TestPokemon', 'TEST-FK', 'Common')
	
insert into sets (set_code, name, language_code, total_cards)
values 
	('Test', 'TestPokemon', 'de', -100)
	
INSERT INTO cards (set_id, name, card_number, rarity)
VALUES 
	((SELECT set_id FROM sets WHERE set_code = 'base1' AND language_code = 'de'), NULL, 'TEST-NULL', 'Common');

INSERT INTO cards (set_id, name, card_number, rarity)
VALUES 
	((SELECT set_id FROM sets WHERE set_code = 'base1' AND language_code = 'de'), 'TestPokemon','4','Common')
on conflict (set_id, card_number) do nothing;

select count(*) from sets

select * from cards;