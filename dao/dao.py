from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from HTTP.responses import Responses
from HTTP.serializers import Serializers


class DAO:

    @staticmethod
    def do_dao_get_currencies():
        con = None
        localserver_path = Path(__file__).resolve().parent.parent
        db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД
        try:
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            res = cur.execute("""
                SELECT
                json_group_array(json_object('id', Currencies.ID, 'name', Currencies.Fullname, 'code', Currencies.Code, 'sign', Currencies.Sign)) 
                FROM Currencies""")
            data_to_respond = res.fetchone()
            return data_to_respond[0]
        except Exception as error:
            return error
        finally:
            if con is not None:
                con.close()  

    @staticmethod
    def do_dao_get_currency(data):
        con = None
        localserver_path = Path(__file__).resolve().parent.parent
        db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД
        try:
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            res = cur.execute("""
                SELECT
                json_object('id', Currencies.ID, 'name', Currencies.Fullname, 'code', Currencies.Code, 'sign', Currencies.Sign)
                FROM Currencies
                WHERE Code = ?""",
                (data,))
            data_to_respond = res.fetchone()
            return data_to_respond[0] if data_to_respond else None
        except Exception as error:
            return error
        finally:
            if con is not None:
                con.close()   
            