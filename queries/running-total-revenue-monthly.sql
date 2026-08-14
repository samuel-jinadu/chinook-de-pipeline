-- running total of revenue over time

WITH YEARMONTHSALES AS (
    SELECT
        INVOICEDATE,
        coalesce(strftime("%Y", INVOICEDATE), "Unknown Year") AS YEAR,
        coalesce(strftime("%m", INVOICEDATE), "Unknown Month") AS MONTH,
        coalesce(sum(TOTAL), 0) AS YEARMONTHTOTAL
    FROM INVOICE
    GROUP BY YEAR, MONTH
)

SELECT
    YEAR,
    MONTH,
    YEARMONTHTOTAL AS MONTHLYREVENUE,
    sum(YEARMONTHTOTAL)
        OVER (
            ORDER BY
                INVOICEDATE
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        )
        AS RUNNINGREVENUEMONTHLY
FROM YEARMONTHSALES
ORDER BY INVOICEDATE
