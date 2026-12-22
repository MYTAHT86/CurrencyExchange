from pydantic import Field, ValidationError, BaseModel
import traceback
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from HTTP.responses import Responses
from HTTP.serializers import Serializers
from HTTP.url_parts import URLParts
from HTTP.parser import Parser
from HTTP.router import Router
from service.service import Service
import errors.errors as Errors



class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):

    

    def do_GET(self):
        try:
            endpoint, data, query = Parser.do_parse(self.path)
            print(endpoint, data, query)
            service_method = Router.route("GET", endpoint)
            print(service_method)
            data_from_service = service_method(endpoint, data, query)
            print(data_from_service)
            Responses.response_200(self, data_from_service)
        except Errors.CurrencyCodeNotInAdressError:
            Responses.response_400(self, "Код валюты отсутствует в адресе")
        except Errors.CurrencyNotFoundError:
            Responses.response_404(self, "Валюта не найдена")
        except Exception as error:
            traceback.print_exc()
            print(error)
            Responses.response_500(self)





MyHTTPServer = HTTPServer(("127.0.0.1", 8001), MyBaseHTTPRequestHandler)

print("Сервер поднят")
MyHTTPServer.serve_forever()