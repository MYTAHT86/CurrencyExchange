from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from service.service import Service

class Router:
    service_methods = {"GET" : {"currencies" : Service.get_currencies, "currency" : Service.get_currency, }}

    @staticmethod
    def route(method, endpoint):
        return Router.service_methods[method][endpoint]




