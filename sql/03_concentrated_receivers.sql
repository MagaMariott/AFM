-- Контрагенты, у которых >70% входящих суммарно от одного отправителя
WITH incoming AS (
    SELECT
        receiver_id,
        sender_id,
        SUM(amount_kzt) AS in_kzt
    FROM transactions
    WHERE receiver_id_valid = 1
      AND sender_id_valid = 1
      AND amount_kzt > 0
    GROUP BY receiver_id, sender_id
),
ranked AS (
    SELECT
        receiver_id,
        sender_id,
        in_kzt,
        SUM(in_kzt) OVER (PARTITION BY receiver_id) AS total_in_kzt,
        ROW_NUMBER() OVER (
            PARTITION BY receiver_id
            ORDER BY in_kzt DESC
        ) AS rn
    FROM incoming
)
SELECT
    receiver_id,
    sender_id AS dominant_sender_id,
    in_kzt,
    total_in_kzt,
    ROUND(100.0 * in_kzt / total_in_kzt, 2) AS share_pct
FROM ranked
WHERE rn = 1
  AND total_in_kzt > 0
  AND 1.0 * in_kzt / total_in_kzt > 0.70
ORDER BY share_pct DESC;
