--  top 3 customers by revenue, but only for invoices from the year ?

WITH cte AS (
    SELECT
        customer.customerid,
        customer.firstname,
        customer.lastname,
        SUM(invoice.total) AS revenue,
        STRFTIME("%Y", invoice.invoicedate) AS year
    FROM invoice INNER JOIN customer
        ON invoice.customerid = customer.customerid
    -- 	WHERE strftime("%Y", Invoice.InvoiceDate) = 2021
    GROUP BY STRFTIME("%Y", invoice.invoicedate), customer.customerid
)

SELECT *
FROM cte
WHERE year = ?
ORDER BY revenue DESC
LIMIT ?
