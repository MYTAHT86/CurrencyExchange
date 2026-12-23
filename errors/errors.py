import sqlite3
from HTTP.responses import Responses

class DaoRespondError(Exception):
    pass

class CurrencyCodeNotInAdressError(Exception):
    pass

class CurrencyNotFoundError(Exception):
    pass

class Errors:
    errors_dictionary = {CurrencyNotFoundError : (Responses.response_404, "Валюта не найдена"), 
                         CurrencyCodeNotInAdressError : (Responses.response_400, "Код валюты отсутствует в адресе"), 
                         DaoRespondError : (Responses.response_500, None),
                         sqlite3.Error : (Responses.response_500, None)}