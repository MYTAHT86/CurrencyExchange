import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
from responses import Responses
from serializers import Serializers

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):
  
    def do_GET(self):
        con = None
        if self.path == "/currencies":
            try:
                con = sqlite3.connect(db_path)
                cur = con.cursor()
                res = cur.execute("SELECT * FROM Currencies")
                data = Serializers.databaseinfo_to_json(res, True)
                Responses.response_200(self, data)
            except:
                Responses.response_500(self)

        elif "/currency" in self.path:
            def read_code(path):
                list_for_code_reading = path.split("/")
                if len(list_for_code_reading) != 3 or not list_for_code_reading[2]:
                    return 400
                return list_for_code_reading[2]

            try:
                code = read_code(self.path)
                if code == 400:
                    Responses.response_400(self, "Код валюты отсутствует в адресе")
                else:
                    con = sqlite3.connect(db_path)
                    cur = con.cursor()
                    res = cur.execute("""
                        SELECT * FROM Currencies
                        WHERE Code Like ?
                        """,
                        (f"{code}",))
                    data = Serializers.databaseinfo_to_json(res)
                    if data is None:
                        Responses.response_404(self)              
                    else:
                        Responses.response_200(self, data)
            except Exception as error:
                print(error)
                Responses.response_500(self)

            finally:
                if con is not None:
                    con.close()                

            
        else: ### Заглушка, которую при деплое надо убрать
            test = { "meesage" : "Пока в работе", "status" : False}
            test_string = json.dumps(test, ensure_ascii=False)
            self.send_response(404, "Error")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(test_string.encode("utf-8"))                
    def do_POST(self):
        length = int(self.headers.get("Content-Length"))
        readed = self.rfile.read(length)
        to_string = readed.decode("utf-8")
        parsed_data = parse_qs(to_string)
        if any(key not in parsed_data for key in ("code", "name", "sign")) or any(len(value) != 1 for value in parsed_data.values()):
            Responses.response_400(self, "Отсутствует нужное поле для формы")
        else:
            try:
                data_to_insert = Serializers.urlinfo_tojson(parsed_data)
                con = sqlite3.connect(db_path)
                cur = con.cursor()
                cur.execute("""
                INSERT INTO Currencies (Code, Fullname, Sign) 
                VALUES (?, ?, ?)
                """, (data_to_insert["code"], data_to_insert["name"], data_to_insert["sign"]))
                con.commit()
                res = cur.execute("""
                    SELECT * FROM Currencies
                    WHERE Code Like ?
                    """,
                    (data_to_insert["code"],))
                data = Serializers.databaseinfo_to_json(res)
                Responses.response_201
            except sqlite3.IntegrityError as error:               
                Responses.response_409(self)
            except Exception as error:
                Responses.response_500(self)
            finally:
                if con is not None:
                    con.close()




MyHTTPServer = HTTPServer(("127.0.0.1", 8001), MyBaseHTTPRequestHandler)

print("Сервер поднят")
MyHTTPServer.serve_forever()