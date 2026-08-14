-- customer who never purchased anything

SELECT Customer.Customerid
FROM Customer FULL OUTER JOIN Invoice
    ON Customer.Customerid = Invoice.Customerid
WHERE Customer.Customerid IS NULL OR Invoice.Customerid IS NULL
