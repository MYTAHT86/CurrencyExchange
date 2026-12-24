from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from controller.controller import Controller

class Router:
    service_methods = {"GET" : {"currencies" : Controller.get_whole_table, 
                                "currency" : Controller.get_currency, 
                                "exchangeRates" : Controller.get_whole_table,
                                "exchangeRate" : Controller.get_exchangerate,
                                "exchange" : Controller.get_exchange}}

    @staticmethod
    def route(method, endpoint):
        return Router.service_methods[method][endpoint]




