from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers

class RouterHTTPRequestHandler(BaseHTTPRequestHandler):
    def route(self):
        command = self.command
        url_path = urlparse(self.path).path
        url_query = urlparse(self.path).query
