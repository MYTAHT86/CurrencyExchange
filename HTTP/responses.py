import json

class Responses:
    def response_200(handler, data):
        handler.send_response(200, "OK")
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(data.encode("utf-8"))
    
    def response_500(handler):
        response = { "message" : "База данных недоступна", "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        handler.send_response(500, "Server Error")
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(response_string.encode("utf-8"))
    
    def response_400(handler, message):        
        response = { "message" : message, "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        handler.send_response(400, "Bad Request")
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(response_string.encode("utf-8"))  

    def response_404(handler):
        response = { "message" : "Валюта не найдена", "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        handler.send_response(404, "Server Error")
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(response_string.encode("utf-8"))    

    def response_201(handler, data):
        handler.send_response(201)
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(data.encode("utf-8"))

    def response_409(handler):
        response = { "message" : "Валюта с таким кодом уже существует", "status" : False}
        response_string = json.dumps(response, ensure_ascii=False)
        handler.send_response(409)
        handler.send_header("Content-Type", "application/json; charset=utf-8")
        handler.end_headers()
        handler.wfile.write(response_string.encode("utf-8")) 
