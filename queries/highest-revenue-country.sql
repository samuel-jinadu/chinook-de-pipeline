-- determines the highest revenue for each country
-- only BillingCountry column can contain nulls

SELECT
    coalesce(BILLINGCOUNTRY, "Unknown Country") AS COUNTRY,
    coalesce(sum(TOTAL), 0) AS SALES
FROM INVOICE
GROUP BY BILLINGCOUNTRY
ORDER BY SALES DESC
LIMIT 1
