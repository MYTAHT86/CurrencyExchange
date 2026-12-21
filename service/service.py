from pydantic import Field, ValidationError, BaseModel
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from HTTP.responses import Responses
from HTTP.serializers import Serializers
from HTTP.router import Router


class Service:

    @staticmethod
    def get_currencies(endpoint, data, query):
        
