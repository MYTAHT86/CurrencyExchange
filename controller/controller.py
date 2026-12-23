from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from dao.dao import DAO
import errors.errors as Errors


class Controller:

    @staticmethod
    def get_currencies(RequestDTO):
        data_from_DB = DAO.do_dao_get_currencies()
        if isinstance(data_from_DB, Exception):
            raise Errors.DaoRespondError
        else:
            return data_from_DB
    @staticmethod
    def get_currency(RequestDTO):
        try:
            if RequestDTO.data is None:
                raise Errors.CurrencyCodeNotInAdressError
            data_from_DB = DAO.do_dao_get_currency(RequestDTO.data)
            print(data_from_DB)
            if isinstance(data_from_DB, Exception):
                raise Errors.DaoRespondError
            else:
                if data_from_DB:
                    return data_from_DB
                else: 
                    raise Errors.CurrencyNotFoundError
        except Errors.DaoRespondError:
            raise Errors.DaoRespondError ### Надо будет создать другую общую ошибку 
        
