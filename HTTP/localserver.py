import json
import sqlite3
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

localserver_path = Path(__file__).resolve().parent.parent
db_path = localserver_path/"db"/"database.db"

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
    def do_GET(self):
        if self.path == "/currencies":
            try:
                con = sqlite3.connect(db_path)
                cur = con.cursor()
                res = cur.execute("SELECT * FROM Currencies")
                data = databaseinfo_to_json(res)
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
                    response = { "message" : "Код валюты отсутствует в адресе", "status" : False}
                    response_string = json.dumps(response, ensure_ascii=False)
                    self.send_response(400, "Server Error")
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(response_string.encode("utf-8"))  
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
        di = json.loads(to_string)
        print(di)
        response = {"message" : "Данные получены", "success" : True}
        response_string = json.dumps(response, ensure_ascii=False)
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(response_string.encode("utf-8"))

def databaseinfo_to_json(result):
    tuples_list = result.fetchall()
    dicts_list = []
    dict_keys = ("id", "code", "name", "sign")
    for tuple in tuples_list:
        current_dict = {}
        for i in range(len(tuple)):
            current_dict[dict_keys[i]] = tuple[i]
        dicts_list.append(current_dict)
    json_list = json.dumps(dicts_list, ensure_ascii=False)
    return json_list



MyHTTPServer = HTTPServer(("127.0.0.1", 8001), MyBaseHTTPRequestHandler)

print("Сервер поднят")
MyHTTPServer.serve_forever()