from pydantic import Field, ValidationError, BaseModel
import traceback
import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from http.server import HTTPServer, BaseHTTPRequestHandler
from HTTP.responses import Responses
from HTTP.serializers import Serializers
from HTTP.DTO import DTO
from HTTP.parser import Parser
from HTTP.router import Router
from dao.dao import DAO
from controller.controller import Controller
from errors.errors import Errors, CurrencyCodeNotInAdressError, CurrencyNotFoundError, DaoRespondError



class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):

    

    def do_GET(self):
        try:
            RequestDTO = Parser.do_parse(self.path)
            print(RequestDTO.endpoint, RequestDTO.data, RequestDTO.query)
            controller_method = Router.route("GET", RequestDTO.endpoint)
            print(controller_method)
            data_from_controller = controller_method(RequestDTO)
            print(data_from_controller)
            Responses.response_200(self, data_from_controller)
        except Exception as error:
            print(error)
            for key in Errors.errors_dictionary:
                if isinstance(error, key):
                    response, message = Errors.errors_dictionary[key]
                    response(self, message)
                    print(key)
                    break
            else:
                Responses.response_500(self)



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