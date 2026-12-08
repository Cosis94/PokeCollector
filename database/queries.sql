select * from cards;
select * from cards where rarity = 'Holo Rare';
select name, card_number from cards;
select name, card_number from cards order by name;
select * from cards where name like 'B%';
select count(*) from cards;
select distinct(rarity) from cards;




insert into cards (set_id, name, card_number, rarity)
values 
	((select set_id from sets where set_code = 'base1' and language_code = 'de' ),'TestPokemon', 'TEST-001', 'Common')


update cards set rarity = 'Rare' where name = 'TestPokemon'

delete from cards where name = 'TestPokemon'

