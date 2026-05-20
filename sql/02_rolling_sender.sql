-- Помесячный rolling-sum (3 месяца) оборота исходящих платежей по каждому отправителю
WITH monthly AS (
    SELECT
        sender_id,
        strftime('%Y-%m', date_iso) AS ym,
        SUM(amount_kzt) AS month_out_kzt
    FROM transactions
    WHERE sender_id_valid = 1
    GROUP BY sender_id, ym
)
SELECT
    sender_id,
    ym,
    month_out_kzt,
    SUM(month_out_kzt) OVER (
        PARTITION BY sender_id
        ORDER BY ym
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS rolling_3m_out_kzt
FROM monthly
ORDER BY sender_id, ym;
