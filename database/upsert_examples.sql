INSERT INTO sets (set_code, name, language_code, total_cards)
VALUES 
	('test_upsert', 'Base Set', 'de', 100)
	
select count(*) as anzahl from sets where set_code = 'test_upsert';

INSERT INTO sets (set_code, name, language_code, total_cards)
VALUES 
	('test_upsert', 'Base Set', 'de', 105) on conflict (set_code, language_code) do update set total_cards = excluded.total_cards; 


INSERT INTO sets (set_code, name, language_code, total_cards)
VALUES 
	('test_upsert', 'Base Set', 'de', 105) on conflict (set_code, language_code) do update set total_cards = excluded.total_cards returning set_id;

delete from sets where set_code = 'test_upsert';