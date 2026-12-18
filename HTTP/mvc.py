from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers
from url_parts import URLParts

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):
  
    def do_GET(self):
        con = None
        url_parts = urlparse(self.path).path.strip("/").split("/")
        Parts = URLParts(first_part=url_parts[0], second_part= len(url_parts) == 2 and url_parts[1] if url_parts[1] else None, third_part=urlparse(self.path).query if urlparse(self.path).query else None)


