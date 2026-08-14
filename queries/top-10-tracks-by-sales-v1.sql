-- determines top 10 tracks by sales ignoring ties, because there is very little variation in sales so a lot of tracks tie


WITH INVOICEJOININVOICELINE AS (
    SELECT
        TRACKID,
        coalesce(UNITPRICE, 0) AS UNITPRICE,
        coalesce(QUANTITY, 0) AS QUANTITY
    FROM INVOICE INNER JOIN INVOICELINE
        ON INVOICE.INVOICEID = INVOICELINE.INVOICEID
),

TRACKSALES AS (
    SELECT
        coalesce(TRACK.NAME, "Unknown Track") AS NAME,
        coalesce(
            sum(
                INVOICEJOININVOICELINE.QUANTITY
                * INVOICEJOININVOICELINE.UNITPRICE
            ),
            0
        ) AS TOTAL
    FROM TRACK INNER JOIN INVOICEJOININVOICELINE
        ON TRACK.TRACKID = INVOICEJOININVOICELINE.TRACKID
    GROUP BY TRACK.TRACKID
    ORDER BY TOTAL DESC
)

SELECT
    NAME,
    TOTAL AS SALES,
    dense_rank() OVER (ORDER BY TOTAL DESC) AS RANK
FROM TRACKSALES
ORDER BY RANK, NAME
LIMIT 10;
