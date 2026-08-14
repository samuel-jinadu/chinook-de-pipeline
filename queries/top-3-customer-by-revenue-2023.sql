--  top 3 customers by revenue, but only for invoices from the year 2023

SELECT
    Customer.Customerid,
    Customer.Firstname,
    Customer.Lastname,
    SUM(Invoice.Total) AS Revenue
FROM Invoice INNER JOIN Customer
    ON Invoice.Customerid = Customer.Customerid
WHERE
    Invoice.Invoicedate > "2022-12-31 23:59:59"
    AND Invoice.Invoicedate < "2024-01-01 00:00:00"
GROUP BY Customer.Customerid
ORDER BY Revenue DESC
LIMIT 3
