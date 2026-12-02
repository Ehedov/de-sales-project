-- =====================================================================
-- Analitik SQL sorğuları (sales_db)
-- =====================================================================

-- Q1. Kateqoriyalar üzrə gəlir, sifariş sayı, orta çek və gəlirdəki pay
SELECT p.category,
       COUNT(*)                                             AS orders,
       SUM(s.total_amount)                                  AS revenue,
       ROUND(AVG(s.total_amount), 2)                        AS avg_check,
       ROUND(100.0 * SUM(s.total_amount) / SUM(SUM(s.total_amount)) OVER (), 2) AS revenue_share_pct
FROM sales s
JOIN products p ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY revenue DESC;

-- Q2. Aylıq gəlir, əvvəlki aya nəzərən artım (%) və kumulyativ gəlir
WITH monthly AS (
    SELECT DATE_TRUNC('month', order_date)::date AS month,
           SUM(total_amount)                     AS revenue
    FROM sales
    GROUP BY 1
)
SELECT month,
       revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 2)        AS mom_growth_pct,
       SUM(revenue) OVER (ORDER BY month)                    AS cumulative_revenue
FROM monthly
ORDER BY month;

-- Q3. Hər regionda ən çox gəlir gətirən 3 məhsul (RANK pəncərə funksiyası)
WITH ranked AS (
    SELECT c.region,
           p.product_name,
           SUM(s.total_amount) AS revenue,
           RANK() OVER (PARTITION BY c.region ORDER BY SUM(s.total_amount) DESC) AS rnk
    FROM sales s
    JOIN cities c   ON c.city_id = s.city_id
    JOIN products p ON p.product_id = s.product_id
    GROUP BY c.region, p.product_name
)
SELECT region, rnk, product_name, revenue
FROM ranked
WHERE rnk <= 3
ORDER BY region, rnk;

-- Q4. Onlayn və mağaza kanallarının müqayisəsi (illər üzrə)
SELECT EXTRACT(YEAR FROM order_date)::int AS year,
       channel,
       COUNT(*)                           AS orders,
       SUM(total_amount)                  AS revenue,
       ROUND(AVG(total_amount), 2)        AS avg_check,
       ROUND(AVG(discount) * 100, 2)      AS avg_discount_pct
FROM sales
GROUP BY 1, 2
ORDER BY 1, 2;

-- Q5. Yaş qrupları üzrə ödəniş üsulu seçimi (FILTER ilə pivot)
SELECT age_group,
       COUNT(*)                                          AS orders,
       COUNT(*) FILTER (WHERE payment_method = 'Kart')   AS kart,
       COUNT(*) FILTER (WHERE payment_method = 'Nağd')   AS nagd,
       COUNT(*) FILTER (WHERE payment_method = 'Kredit') AS kredit,
       COUNT(*) FILTER (WHERE payment_method = 'Taksit') AS taksit,
       ROUND(AVG(total_amount), 2)                       AS avg_check
FROM sales
GROUP BY age_group
ORDER BY age_group;

-- Q6. Orta gəlirdən yuxarı olan şəhərlər (subquery + HAVING)
SELECT c.city_name,
       c.region,
       SUM(s.total_amount) AS revenue
FROM sales s
JOIN cities c ON c.city_id = s.city_id
GROUP BY c.city_name, c.region
HAVING SUM(s.total_amount) > (
    SELECT AVG(city_rev) FROM (
        SELECT SUM(total_amount) AS city_rev FROM sales GROUP BY city_id
    ) t
)
ORDER BY revenue DESC;
