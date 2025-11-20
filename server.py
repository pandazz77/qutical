from qgis.core import QgsApplication, QgsProject
from qgis.server import QgsServer, QgsServerRequest, QgsBufferServerResponse
from flask import Flask, request, Response, send_from_directory
from flask_cors import CORS

app = Flask(__name__,static_folder="static")
CORS(app)
qgs = QgsApplication([], False)
# qgs.initQgis()


project = QgsProject.instance()
project.read("/mnt/sdb1/dev/qgis-nautical/data/symbologieS57.qgs")
server = QgsServer()

@app.route("/ows",methods=['GET','POST'])
def handle_ows():
    print(request.url)
    # Создание объекта запроса
    qgs_request = QgsServerRequest(
        request.url,
        # request.method,
        # dict(request.headers),
        # request.get_data()
    )

    # Создание объекта ответа
    qgs_response = QgsBufferServerResponse()

    # Обработка запроса сервером QGIS
    server.handleRequest(qgs_request, qgs_response, project)

    # Возврат ответа Flask
    headers = dict(qgs_response.headers())
    headers['Access-Control-Allow-Origin'] = '*'
    headers['Access-Control-Allow-Methods'] = 'GET, POST'
    headers['Access-Control-Allow-Headers'] = '*'
    content = qgs_response.body()
    mime_type = headers.get('Content-Type', 'application/octet-stream')
    return Response(content, status=qgs_response.statusCode(), headers=headers, mimetype=mime_type)

@app.route('/api/layers')
def get_layers():
    layers = {}
    print(project.mapLayers())
    for layer_id, layer in project.mapLayers().items():
        layers[layer_id] = {
            'name': layer.name(),
            'type': layer.type(),  # 0 = векторный, 1 = растровый
            'crs': layer.crs().authid() if layer.crs() else None
        }
    return {'layers': layers}

@app.route('/')
def index():
    return send_from_directory("static","index.html")

if __name__ == "__main__":
    app.run(debug=False,host='0.0.0.0',port=5000)