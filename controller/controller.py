from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from dao.getdao import DAO
import errors.errors as Errors
from service.service import Service


class Controller:

    @staticmethod
    def get_whole_table(RequestDTO):
        if RequestDTO.endpoint == "currencies":
            data_from_DB = DAO.do_dao_get_currencies()
        elif RequestDTO.endpoint == "exchangeRates":
            data_from_DB = DAO.do_dao_get_exchangerates()
        else:
            raise Errors.DaoRespondError
        if isinstance(data_from_DB, Exception):
            raise Errors.DaoRespondError
        else:
            if data_from_DB:
                return data_from_DB
            else:
                raise Errors.DaoRespondError

    @staticmethod
    def get_currency(RequestDTO):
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

    
    @staticmethod
    def get_exchangerate(RequestDTO):
        if RequestDTO.data is None:
            raise Errors.CurrencyCodesNotInAdressError
        data_from_DB = DAO.do_dao_get_exchangerate(RequestDTO.data)
        print(data_from_DB)
        if isinstance(data_from_DB, Exception):
            raise Errors.DaoRespondError
        else:
            if data_from_DB:
                return data_from_DB
            else: 
                raise Errors.ExchangeRateNotFoundError

    @staticmethod
    def get_exchange(RequestDTO):
        service_response = Service.do_exchange(RequestDTO)
        return service_response


    
        
