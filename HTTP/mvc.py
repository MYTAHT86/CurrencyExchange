from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers
from url_parts import URLParts
from parser import Parser
from router import Router
from service.service import Service

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):

    

    def do_GET(self):
        con = None
        method_path = self.path
        endpoint, data, query = Parser.do_parse(method_path)
        service_method = Router.route("GET", endpoint)




