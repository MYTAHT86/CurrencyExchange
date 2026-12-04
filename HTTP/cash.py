



MyHTTPServer.serve_forever()




con = sqlite3.connect(db_path)
cur = con.cursor()
res = cur.execute("SELECT * FROM Currencies")
print(res.fetchall())




                    res = cur.execute(""" 
                    SELECT 
                    json_group_array(
                    json_object('id', ExchangeRates.ID, 
                    'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign), 
                    'targetCurrency, json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                    'rate', ExchangeRates.Rate))
                    FROM ExchangeRates
                    JOIN Currencies AS baseCurrency
                        ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                    JOIN Currencies AS targetCurrency
                        ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                    """)



                    res = cur.execute("SELECT json_object('id', 1);")
                    print(res.fetchone())
                    res = cur.execute("SELECT json_group_array(json_object('id', 1));")
                    print(res.fetchone())
                    res = cur.execute("SELECT sqlite_version();")
                    print(res.fetchone())