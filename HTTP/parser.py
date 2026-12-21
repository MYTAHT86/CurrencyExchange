from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers
from url_parts import URLParts


class Parser:

    @staticmethod
    def do_parse(method_path):
        url_parts = urlparse(method_path).path.strip("/").split("/")
        Parts = URLParts(endpoint=url_parts[0], data= url_parts[1] if len(url_parts) == 2 and url_parts[1] else None, query=urlparse(method_path).query if urlparse(method_path).query else None)
        return Parts.endpoint, Parts.data, Parts.query