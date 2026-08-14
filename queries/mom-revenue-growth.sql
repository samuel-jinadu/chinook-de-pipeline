-- month‑over‑month revenue growth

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
    coalesce(
        round((
            (YEARMONTHTOTAL - lag(YEARMONTHTOTAL) OVER (ORDER BY INVOICEDATE))
            / lag(YEARMONTHTOTAL) OVER (ORDER BY INVOICEDATE)
        )
        * 100,
        2),
        0)
        AS MOMREVENUE
FROM YEARMONTHSALES
ORDER BY INVOICEDATE
