-- calculates the category of country based on its sales, it uses average and 2 as a coefficient instead of a sophisticated standard deviation calculation

WITH COUNTRYSALES AS (

    SELECT
        BILLINGCOUNTRY,
        coalesce(sum(TOTAL), 0) AS SALES,
        avg(sum(TOTAL)) OVER () AS AVGSALES
    FROM INVOICE
    GROUP BY BILLINGCOUNTRY
    ORDER BY SALES DESC
)

SELECT
    BILLINGCOUNTRY AS COUNTRY,
    SALES,
    CASE
        WHEN SALES > 2 * AVGSALES THEN "High"
        WHEN SALES < AVGSALES / 2 THEN "Low"
        ELSE "Average"
    END AS SALESCATEGORY
FROM COUNTRYSALES
