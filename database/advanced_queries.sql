/*Lektion 4 
Aufgabe 1.1: Wie viele Karten befinden sich in deiner Datenbank?*/
select count(*) as total_cards from cards; /*1134*/
/*Aufgabe 1.2: Wie viele Sets befinden sich in deiner Datenbank?*/
select count(*) as total_sets from sets; /*6*/
/*Aufgabe 1.3: Wie viele unterschiedliche Kartennamen existieren?*/
select count(distinct name) as unique_cardnames from cards; /*675*/
/*Aufgabe 1.4: Wie viele Karten besitzen keine Information über ihre Seltenheit?*/
select count(*) as missing_rarities  from cards where rarity is NULL; /*1134*/
/*Aufgabe 1.5: Wie groß ist die durchschnittliche Kartenanzahl eines Sets laut der Tabelle sets?*/
select avg(total_cards) from sets; /*155*/
/*Aufgabe 1.6: Wie viele Karten gehören laut Set-Metadaten zum jeweils größten und kleinsten Set?*/
select min(total_cards), max(total_cards) from sets; /*min:102; max:198*/
/*Zusatzaufgabe für Validierung der Differenz der Kartenanzahl*/
select s.set_id, s.name, s.language_code, s.total_cards, COUNT(c.set_id) AS actual_cards, COUNT(c.set_id) - s.total_cards AS difference
FROM sets AS s
LEFT JOIN cards AS c ON c.set_id = s.set_id
GROUP by s.set_id, s.name, s.language_code, s.total_cards
ORDER by difference DESC, s.language_code ASC;


/*Aufgabe 2.1: Anzahl der Sets pro Sprache.*/
select count(*) as anzahl, language_code as language from sets group by language;
/*Aufgabe 2.2: Anzahl der Karten pro Seltenheitsstufe.*/
select count(*), rarity as rarity from cards group by rarity;
/*Aufgabe 2.3: Anzahl der Karten pro Set-ID.*/
select count(*), set_id as ID from cards group by ID order by ID asc;
/*Aufgabe 2.4: Sortiere die Ergebnisse jeweils absteigend nach Anzahl.*/
select count(*), set_id as ID from cards group by ID order by count(*) desc;
/*Aufgabe 2.5: Ermittle die fünf häufigsten Kartennamen.*/ 
select name, count(*) as card_count from cards group by name having count(*) > 5 order by card_count desc;
/*Aufgabe 2.6: Zeige alle set_id mit mehr als 100 importierten Karten.*/
select set_id, count(*) as set_count from cards group by set_id having count(*) > 100 order by set_id desc;
/*Aufgabe 2.7: Suche alle Kartennamen, die mit P beginnen und mindestens zweimal vorkommen.*/
select name, count(*) as name_count from cards where name like 'P%' group by name having count(*) >2;


/*Aufgabe 4.1: Zeige alle Karten inklusive Set-Name und Sprache an.*/
select c.name, s.language_code, s.name from cards as c left join sets as s on c.set_id = s.set_id;
/*Aufgabe 4.2: Ermittle die Gesamtanzahl aller importierten Karten pro Sprache.*/
select s.language_code, count(s.name) as Anzahl_Karten from cards as c left join sets as s on c.set_id = s.set_id group by language_code ;
/*Aufgabe 4.3: Ermittle die importierte Kartenanzahl pro Set und Seltenheitsstufe.*/
select s.name, count(s.name), c.rarity as Anzahl_Karten from cards as c left join sets as s on c.set_id = s.set_id group by s.name, c.rarity ;
/*Aufgabe 4.4: Zeige ausschließlich Sets an, für die noch keine Karten importiert wurden.*/
select  s.name from cards as c left join sets as s on c.set_id = s.set_id group by s.name HAVING COUNT(c.card_id) = 0;


/*Aufgabe 5.1: Ermittle alle Sets mit der höchsten offiziellen Kartenanzahl. Verwende eine Subquery mit MAX().*/
select * from sets where total_cards = (select max(total_cards) from sets);
/*Aufgabe 5.2: Zeige alle Karten aus englischsprachigen Sets an. Verwende IN.*/
select card_number, name from cards where set_id in (select set_id from sets where language_code = 'en');
/*Aufgabe 5.3: Ermittle alle Sets ohne importierte Karten. Verwende diesmal NOT EXISTS.*/
SELECT * FROM sets AS s WHERE NOT EXISTS (SELECT 1 FROM cards AS c WHERE c.set_id = s.set_id);

/*Aufgabe 6: Erstelle eine CTE namens language_statistics, welche folgende Informationen enthält:
- Sprache
- Anzahl aller Sets
- Anzahl aller importierten Karten
Verwende anschließend die CTE, um nur Sprachen mit mehr als 100 importierten Karten anzuzeigen.*/
WITH language_statistics AS (SELECT s.language_code, COUNT(DISTINCT s.set_id) AS anzahl_sets, COUNT(c.card_id) AS imported_cards FROM sets AS s LEFT JOIN cards AS c ON s.set_id = c.set_id GROUP BY s.language_code)
SELECT * FROM language_statistics WHERE imported_cards > 100 ORDER BY imported_cards DESC;

/*Aufgabe 7.1: Erstelle eine Rangliste aller Sets unabhängig von der Sprache.*/
select name, language_code, total_cards, dense_rank() over(order by total_cards desc nulls last) as set_rank from sets where total_cards is not null order by set_rank asc, language_code, name;
/*Aufgabe 7.2: Erstelle eine separate Rangliste pro Sprache, diesmal anhand der tatsächlich importierten Kartenanzahl. Kombiniere dafür eine CTE mit einer Window Function.*/
with statistic as (select s.set_id, s.name, s.language_code, count(c.card_id) as imported_cards from sets as s left join cards as c on s.set_id = c.set_id group by s.set_id, s.name, s.language_code) 
select name, language_code, imported_cards, dense_rank() over(partition by language_code order by imported_cards desc nulls last) as set_rank from statistic where imported_cards is not null order by language_code asc,set_rank asc, name asc;
/*Aufgabe 7.3: Zeige die drei größten verfügbaren Sets pro Sprache an*/
with statistic as (select s.set_id, s.name, s.language_code, count(c.card_id) as imported_cards from sets as s left join cards as c on s.set_id = c.set_id group by s.set_id, s.name, s.language_code),
ranked_sets as (select name, language_code, imported_cards, dense_rank() over(partition by language_code order by imported_cards desc) as set_rank from statistic )
select name, language_code, imported_cards, set_rank from ranked_sets WHERE set_rank <= 2 ORDER BY language_code ASC, set_rank ASC, name ASC;


SELECT
    name,
    language_code,
    total_cards
FROM sets
WHERE total_cards > (
    SELECT AVG(total_cards)
    FROM sets
)
ORDER BY total_cards DESC;

SELECT
    s.name AS set_name,
    s.language_code,
    COUNT(c.card_id) AS imported_cards
FROM sets AS s
LEFT JOIN cards AS c
    ON s.set_id = c.set_id
GROUP BY
    s.set_id,
    s.name,
    s.language_code
ORDER BY imported_cards DESC;