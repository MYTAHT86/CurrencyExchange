from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):
  
    def do_GET(self):
        con = None
        url_parts = urlparse(self.path).path.strip("/").split("/")
        try:
            if url_parts[0]== "currencies":
                try:
                    con = sqlite3.connect(db_path)
                    cur = con.cursor()
                    res = cur.execute("SELECT * FROM Currencies")
                    data = Serializers.databaseinfo_to_json(res, True)
                    Responses.response_200(self, data)
                except:
                    Responses.response_500(self)

            elif url_parts[0] == "currency":
                try:
                    if len(url_parts) != 2 or not url_parts[1]:
                        Responses.response_400(self, "Код валюты отсутствует в адресе")
                    else:
                        con = sqlite3.connect(db_path)
                        cur = con.cursor()
                        res = cur.execute("""
                            SELECT * FROM Currencies
                            WHERE Code = ?
                            """,
                            (f"{url_parts[1]}",))
                        data = Serializers.databaseinfo_to_json(res)
                        if data is None:
                            Responses.response_404(self, "Валюта не найдена")              
                        else:
                            Responses.response_200(self, data)
                except Exception as error:
                    print(error)
                    Responses.response_500(self)


            elif url_parts[0] == "exchangeRates":
                try:
                    con = sqlite3.connect(db_path)
                    cur = con.cursor() ### НИЖЕ ПОЛУЧАЮ ДАННЫЕ УЖЕ В JSON ФОРМАТЕ, В БУДУЮЩЕМ НАДО ОЦЕНИТЬ ВЕЗДЕ ЛИ Я МОГУ ТАК СДЕЛАТЬ                 
                    res = cur.execute(""" 
                    SELECT 
                    json_group_array(
                    json_object('id', ExchangeRates.ID, 
                    'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign), 
                    'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                    'rate', ExchangeRates.Rate))
                    FROM ExchangeRates
                    JOIN Currencies AS baseCurrency
                        ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                    JOIN Currencies AS targetCurrency
                        ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                    """)
                    check = res.fetchone()           
                    data = check[0] if check is not None else None
                    Responses.response_200(self, data)
                except Exception as error:
                    print(error)
                    Responses.response_500(self)
            
            elif url_parts[0] == "exchangeRate":
                try:
                    if len(url_parts) != 2 or not url_parts[1]:
                        Responses.response_400(self, "Коды валют пары отсутствуют в адресе")
                    else:
                        con = sqlite3.connect(db_path)
                        cur = con.cursor()
                        res = cur.execute("""
                        SELECT
                        json_object('id', ExchangeRates.ID,
                        'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign),
                        'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                        'rate', ExchangeRates.Rate)
                        FROM ExchangeRates
                        JOIN Currencies AS baseCurrency
                            ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                        JOIN Currencies AS targetCurrency
                            ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                        WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                        """,
                        (f"{url_parts[1][0:3]}", f"{url_parts[1][3:6]}"))   
                        check = res.fetchone()            
                        data = check[0] if check is not None else None
                        if data is None:
                            Responses.response_404(self, "Обменный курс для пары не найден")            
                        else:
                            Responses.response_200(self, data)
                except Exception as error:
                    print(error)
                    Responses.response_500(self)

            elif url_parts[0] == "exchange":
                after_path = urlparse(self.path).query
                try:
                    if all(word in after_path for word in ("from", "to", "amount")):
                        base_currency = after_path[after_path.index("from=") + 5: after_path.index("&to=")]
                        target_currency = after_path[after_path.index("&to=") + 4: after_path.index("&amount=")]
                        amount = float(after_path[after_path.index("&amount=") + 8:])
                        con = sqlite3.connect(db_path)
                        cur = con.cursor()
                        res = cur.execute("""
                        SELECT
                        ExchangeRates.Rate
                        FROM ExchangeRates
                        JOIN Currencies AS baseCurrency
                            ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                        JOIN Currencies AS targetCurrency
                            ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                        WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                        """,
                        (base_currency, target_currency))
                        check = res.fetchone()
                        data = check[0] if check is not None else None
                        if data:
                            rate = float(data)
                            convertedAmount = rate * amount
                            print(convertedAmount)
                            res = cur.execute(""" 
                            SELECT 
                            json_object(
                            'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign), 
                            'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                            'rate', ExchangeRates.Rate,
                            'amount', ?,
                            'convertedAmount', ?)
                            FROM ExchangeRates
                            JOIN Currencies AS baseCurrency
                                ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                            JOIN Currencies AS targetCurrency
                                ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                            WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                            """,
                            (amount, convertedAmount, base_currency, target_currency))
                            data = res.fetchone()
                            Responses.response_200(self, data[0])
                            return
                        else:
                            cur = con.cursor()
                            res = cur.execute("""
                            SELECT
                            ExchangeRates.Rate
                            FROM ExchangeRates
                            JOIN Currencies AS baseCurrency
                                ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                            JOIN Currencies AS targetCurrency
                                ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                            WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                            """,
                            (target_currency, base_currency))
                            check = res.fetchone()
                            data = check[0] if check is not None else None
                            print(data)
                            if data:
                                rate = 1 / float(data)
                                convertedAmount = rate * amount
                                print(convertedAmount)
                                res = cur.execute(""" 
                                SELECT 
                                json_object(
                                'baseCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign), 
                                'targetCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign),
                                'rate', ?,
                                'amount', ?,
                                'convertedAmount', ?)
                                FROM ExchangeRates
                                JOIN Currencies AS baseCurrency
                                    ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                                JOIN Currencies AS targetCurrency
                                    ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                                WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                                """,
                                (rate, amount, convertedAmount, target_currency, base_currency))
                                data = res.fetchone()
                                print(data)
                                Responses.response_200(self, data[0])
                                return
                            else:
                                res = cur.execute("""
                                SELECT
                                Exchangerates.Rate, targetCurrency.Rate
                                FROM ExchangeRates
                                JOIN ExchangeRates as targetCurrency
                                    ON ExchangeRates.BaseCurrencyID = targetCurrency.BaseCurrencyID
                                JOIN Currencies as SameBaseCurrency
                                    ON ExchangeRates.BaseCurrencyID = SameBaseCurrency.ID
                                JOIN Currencies AS FromCurrency
                                    ON ExchangeRates.TargetCurrencyID = FromCurrency.ID
                                JOIN Currencies AS ToCurrency
                                    ON targetCurrency.TargetCurrencyID = ToCurrency.ID
                                WHERE FromCurrency.Code = ? AND ToCurrency.Code = ? AND SameBaseCurrency.Code = 'USD' 
                                
                                """,
                                (base_currency, target_currency))
                                check = res.fetchone()
                                base_rate, target_rate = (check[0], check[1]) if check is not None else (None, None)
                                if base_rate and target_rate:
                                    rate = float(target_rate) / float(base_rate)
                                    convertedAmount = rate * amount
                                    print(rate, convertedAmount, base_currency, target_currency)
                                    res = cur.execute(""" 
                                    SELECT 
                                    json_object(
                                    'baseCurrency', json_object('id', Currencies.ID, 'code', Currencies.Code, 'name', Currencies.FullName, 'sign', Currencies.Sign), 
                                    'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                                    'rate', ?,
                                    'amount', ?,
                                    'convertedAmount', ?)
                                    FROM Currencies
                                    JOIN Currencies AS targetCurrency
                                    WHERE Currencies.Code = ? AND targetCurrency.Code = ?
                                    """,
                                    (rate, amount, convertedAmount, base_currency, target_currency))
                                    data = res.fetchone()
                                    Responses.response_200(self, data[0])
                                    return

                                else:
                                    pass
                                
                    

                except Exception as error:
                    print(error)
                    Responses.response_500(self)
            
            else: ### Заглушка, которую при деплое надо убрать
                test = { "meesage" : "Пока в работе", "status" : False}
                test_string = json.dumps(test, ensure_ascii=False)
                self.send_response(404, "Error")
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(test_string.encode("utf-8")) 
            
        finally:
            if con is not None:
                con.close()             

                           
    def do_POST(self):
        length = int(self.headers.get("Content-Length"))
        readed = self.rfile.read(length)
        to_string = readed.decode("utf-8")
        parsed_data = parse_qs(to_string)
        try:
            if any(key in parsed_data for key in ("code", "name", "sign")):
                if any(key not in parsed_data for key in ("code", "name", "sign")) or any(len(value) != 1 for value in parsed_data.values()):
                    Responses.response_400(self, "Отсутствует нужное поле для формы")
                else:
                    try:
                        data_to_insert = Serializers.currencies_urlinfo_to_json(parsed_data)
                        con = sqlite3.connect(db_path)
                        cur = con.cursor()
                        cur.execute("""
                        INSERT INTO Currencies (Code, Fullname, Sign) 
                        VALUES (?, ?, ?)
                        """, (data_to_insert["code"], data_to_insert["name"], data_to_insert["sign"]))
                        if cur.rowcount: 
                            con.commit()
                            res = cur.execute("""
                                SELECT * FROM Currencies
                                WHERE Code Like ?
                                """,
                                (data_to_insert["code"],))
                            data = Serializers.databaseinfo_to_json(res)
                            Responses.response_201(self, data)
                        else:
                            Responses.response_409(self, "Валюта с таким кодом уже существует")
                    except sqlite3.IntegrityError as error:               
                        Responses.response_409(self, "Валюта с таким кодом уже существует")
                    except Exception as error:
                        Responses.response_500(self)
            elif any(key in parsed_data for key in ("baseCurrencyCode", "targetCurrencyCode", "rate")):
                if any(key not in parsed_data for key in ("baseCurrencyCode", "targetCurrencyCode", "rate")) or any(len(value) != 1 for value in parsed_data.values()):
                    Responses.response_400(self, "Отсутствует нужное поле для формы")
                else:
                    try:
                        data_to_insert = Serializers.exchangerates_urlinfo_to_json(parsed_data)
                        con = sqlite3.connect(db_path)
                        cur = con.cursor()
                        cur.execute("""
                        INSERT INTO ExchangeRates (BaseCurrencyId, TargetCurrencyId, Rate)
                        SELECT baseCurrency.ID, targetCurrency.ID, ?
                        FROM Currencies AS baseCurrency
                        CROSS JOIN Currencies AS targetCurrency
                        WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                        """,
                        (data_to_insert["rate"], data_to_insert["baseCurrencyCode"], data_to_insert["targetCurrencyCode"]))
                        if cur.rowcount:
                            con.commit()
                            res = cur.execute("""
                            SELECT
                            json_object('id', ExchangeRates.ID,
                            'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign),
                            'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                            'rate', ExchangeRates.Rate)
                            FROM exchangeRates
                            JOIN Currencies AS baseCurrency
                                ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                            JOIN Currencies AS targetCurrency
                                ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                            WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                                """,
                            (data_to_insert["baseCurrencyCode"], data_to_insert["targetCurrencyCode"]))
                            check = res.fetchone()
                            data = check[0] if check is not None else None
                            if data is None:
                                Responses.response_500(self)
                            else:
                                Responses.response_201(self, data)
                        else:
                            Responses.response_404(self, "Одна (или обе) валюта из валютной пары не существует в БД")
                    except sqlite3.IntegrityError as error:              
                        Responses.response_409(self, "Валютная пара с таким кодом уже существует")
                    except Exception as error:
                        Responses.response_500(self)                   
        finally:
            if con is not None:
                con.close()

    def do_PATCH(self):
        length = int(self.headers.get("Content-Length"))
        readed = self.rfile.read(length)
        to_string = readed.decode("utf-8")
        parsed_data = parse_qs(to_string)
        try:
            if "rate" not in parsed_data or any(len(value) != 1 for value in parsed_data.values()):
                Responses.response_400(self, "Отсутствует нужное поле для формы")
            else:
                try: 
                    con = None
                    url_parts = urlparse(self.path).path.strip("/").split("/")

                    if url_parts[0] != "exchangeRate":
                        raise ValueError ### ПОКА ОШИБКА НЕ СООТВЕТСТВУЕТ СВОЕМУ ТИПУ, НАДО БУДЕТ ПОДУМАТЬ ОСТАВИТЬ ТАК ИЛИ ПЕРЕДЕЛАТЬ
                    rate = json.dumps(float(parsed_data["rate"][0]))
                    con = sqlite3.connect(db_path)
                    cur = con.cursor()
                    cur.execute("""
                    UPDATE ExchangeRates 
                    SET Rate = ?
                    FROM Currencies AS baseCurrency
                    CROSS JOIN Currencies AS targetCurrency
                    WHERE 
                        ExchangeRates.BaseCurrencyID = baseCurrency.ID
                        AND ExchangeRates.TargetCurrencyID = targetCurrency.ID
                        AND baseCurrency.Code = ?
                        AND targetCurrency.Code = ?
                    """,
                    (rate, url_parts[1][0:3], url_parts[1][3:6]))
                    if cur.rowcount:
                        con.commit()
                        res = cur.execute("""
                        SELECT
                        json_object('id', ExchangeRates.ID,
                        'baseCurrency', json_object('id', baseCurrency.ID, 'code', baseCurrency.Code, 'name', baseCurrency.FullName, 'sign', baseCurrency.Sign),
                        'targetCurrency', json_object('id', targetCurrency.ID, 'code', targetCurrency.Code, 'name', targetCurrency.Fullname, 'sign', targetCurrency.Sign),
                        'rate', ExchangeRates.Rate)
                        FROM exchangeRates
                        JOIN Currencies AS baseCurrency
                            ON ExchangeRates.BaseCurrencyID = baseCurrency.ID
                        JOIN Currencies AS targetCurrency
                            ON ExchangeRates.TargetCurrencyID = targetCurrency.ID
                        WHERE baseCurrency.Code = ? AND targetCurrency.Code = ?
                            """,
                        (url_parts[1][0:3], url_parts[1][3:6]))
                        check = res.fetchone()
                        data = check[0] if check is not None else None
                        if data is None:
                            Responses.response_500(self)
                        else:
                            Responses.response_200(self, data)
                    else:
                        Responses.response_404(self, "Валютная пара отсутствует в базе данных")
                except sqlite3.IntegrityError as error:              
                    Responses.response_404(self, "Валютная пара отсутствует в базе данных")
                    return          
                except ValueError as error:
                    Responses.response_400(self, "Отсутствует нужное поле для формы")
                    return
                except Exception as error:
                    print(error)
                    Responses.response_500(self)  
                    return       
        except ValueError as error:
            Responses.response_400(self, "Отсутствует нужное поле для формы")

        finally:
            if con is not None:
                con.close()


                







MyHTTPServer = HTTPServer(("127.0.0.1", 8001), MyBaseHTTPRequestHandler)

print("Сервер поднят")
MyHTTPServer.serve_forever()