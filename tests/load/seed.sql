-- psql -v owner=... ONLY for the disposable test account
INSERT INTO entries(owner,dedup,kind,category,day,amount,state)
SELECT :owner,gen_random_uuid(),'expense','Дом',DATE '2024-01-01'+(n%1000),100,'active'
FROM generate_series(1,10000) AS n;
