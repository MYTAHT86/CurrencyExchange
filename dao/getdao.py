from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from HTTP.responses import Responses
from HTTP.serializers import Serializers


class DAO:
    con = None
    localserver_path = Path(__file__).resolve().parent.parent
    db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

    @staticmethod
    def dao_db_close_check():
        if DAO.con is not None:
            DAO.con.close()  


    @staticmethod
    def do_dao_get_currencies():
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
            res = cur.execute("""
                SELECT
                json_group_array(json_object('id', Currencies.ID, 'name', Currencies.Fullname, 'code', Currencies.Code, 'sign', Currencies.Sign)) 
                FROM Currencies""")
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_currency(data):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
            res = cur.execute("""
                SELECT
                json_object('id', Currencies.ID, 'name', Currencies.Fullname, 'code', Currencies.Code, 'sign', Currencies.Sign)
                FROM Currencies
                WHERE Code = ?""",
                (data,))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_exchangerates():
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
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
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_exchangerate(data):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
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
                (data[0:3], data[3:6]))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_two_exchangerates(base_currency, target_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource: 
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
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_exchange_response(amount, convertedamount, base_currency, target_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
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
                (amount, convertedamount, base_currency, target_currency))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_reverse_exchangerate(base_currency, target_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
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
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_reverse_exchange_response(rate, amount, convertedamount, target_currency, base_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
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
                (rate, amount, convertedamount, target_currency, base_currency))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None

    @staticmethod
    def do_dao_get_cross_exchangerate(base_currency, target_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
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
            data_fronm_DB = res.fetchone()
            base_rate, target_rate = (data_fronm_DB[0], data_fronm_DB[1]) if data_fronm_DB is not None else (None, None)
            return base_rate, target_rate

    @staticmethod
    def do_exchange_cross_response(rate, amount, convertedamount, base_currency, target_currency):
        con = sqlite3.connect(DAO.db_path)
        with closing(con) as resource:
            cur = con.cursor()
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
                (rate, amount, convertedamount, base_currency, target_currency))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None
