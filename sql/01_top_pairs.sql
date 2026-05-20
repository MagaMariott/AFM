-- Топ-10 пар контрагентов по суммарному обороту (входящий + исходящий по паре)
SELECT
    MIN(sender_id, receiver_id) AS id_a,
    MAX(sender_id, receiver_id) AS id_b,
    SUM(amount_kzt) AS turnover_kzt
FROM transactions
WHERE sender_id_valid = 1
  AND receiver_id_valid = 1
GROUP BY id_a, id_b
ORDER BY turnover_kzt DESC
LIMIT 10;
