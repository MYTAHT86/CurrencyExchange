import json
import sqlite3
from pathlib import Path
from urllib.parse import parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database_test.db"     ### ПОКА ЧТО ТЕСТОВАЯ БД

class MyBaseHTTPRequestHandler(BaseHTTPRequestHandler):
    def response_200(self, data):
        self.send_response(200, "OK")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(data.encode("utf-8"))
    def response_500(self):
        response = { "message" : "База данных недоступна", "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        self.send_response(500, "Server Error")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(response_string.encode("utf-8"))
    def response_400(self, message):        
        response = { "message" : message, "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        self.send_response(400, "Bad Request")
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(response_string.encode("utf-8"))  
    
    def do_GET(self):
        if self.path == "/currencies":
            try:
                con = sqlite3.connect(db_path)
                cur = con.cursor()
                res = cur.execute("SELECT * FROM Currencies")
                data = databaseinfo_to_json(res, True)
                self.response_200(data)
            except:
                self.response_500()

        elif "/currency" in self.path:
            def read_code(path):
                list_for_code_reading = path.split("/")
                if len(list_for_code_reading) != 3 or not list_for_code_reading[2]:
                    return 400
                return list_for_code_reading[2]

            try:
                code = read_code(self.path)
                if code == 400:
                    self.response_400("Код валюты отсутствует в адресе")
                else:
                    con = sqlite3.connect(db_path)
                    cur = con.cursor()
                    res = cur.execute("""
                        SELECT * FROM Currencies
                        WHERE Code Like ?
                        """,
                        (f"{code}",))
                    data = databaseinfo_to_json(res)
                    if data == "[]":
                        response = { "message" : "Валюта не найдена", "status" : False}
                        response_string = json.dumps(response, ensure_ascii=False)
                        self.send_response(404, "Server Error")
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(response_string.encode("utf-8"))

                    elif data == 400:
                        response = { "message" : "Код валюты отсутствует в адресе", "status" : False}
                        response_string = json.dumps(response, ensure_ascii=False)
                        self.send_response(400, "Server Error")
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(response_string.encode("utf-8"))               
                    else:
                        self.response_200(data)
            except Exception as error:
                print(error)
                self.response_500()

            


        else:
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
            self.response_400("Отсутствует нужное поле для формы")
        else:
            try:
                data_to_insert = urlinfo_tojson(parsed_data)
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
                data = databaseinfo_to_json(res)
                self.send_response(201)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(data.encode("utf-8"))
            except sqlite3.IntegrityError as error:               
                response = { "message" : "Валюта с таким кодом уже существует", "status" : False}
                response_string = json.dumps(response, ensure_ascii=False)
                self.send_response(409)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(response_string.encode("utf-8")) 
            except Exception as error:
                self.response_500()
            finally:
                if con is not None:
                    con.close()


def databaseinfo_to_json(result, return_array=False):
    tuples_list = result.fetchall()
    dicts_list = []
    dict_keys = ("id", "code", "name", "sign")
    for tuple in tuples_list:
        current_dict = {}
        for i in range(len(tuple)):
            current_dict[dict_keys[i]] = tuple[i]
        dicts_list.append(current_dict)
    if return_array:
        lson_data = json.dumps(dicts_list, ensure_ascii=False)
    else:
        json_data = json.dumps(dicts_list[0], ensure_ascii=False)
    return json_data
def urlinfo_tojson(parsed_data):
    dict_to_insert = {}
    dict_keys = ("code", "name", "sign")
    for key_name in dict_keys:
        for key, value in parsed_data.items():
            if key_name == key:
                dict_to_insert[key_name] = value[0]
    return dict_to_insert



MyHTTPServer = HTTPServer(("127.0.0.1", 8001), MyBaseHTTPRequestHandler)

print("Сервер поднят")
MyHTTPServer.serve_forever()