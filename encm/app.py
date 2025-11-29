from flask import Flask, request, Response, send_from_directory, render_template, jsonify
from flask_cors import CORS
from manager import ENCManager
import os
from pathlib import Path
import tempfile
import shutil

if "QUTICAL_CHARTS_DIR" in os.environ:
    ENCM_DIR = os.environ["QUTICAL_CHARTS_DIR"]
else:
    _current_dir = Path(os.path.dirname(os.path.abspath(__file__)))
    ENCM_DIR = _current_dir / ".." / "data"

app = Flask("ENCmanager",static_folder="static")
CORS(app)
manager = ENCManager(ENCM_DIR)

@app.route("/ecnm/api/charts", methods=["GET"])
def get_charts():
    return jsonify(manager.charts)

@app.route("/ecnm/api/charts/add",methods=["POST"])
def upload_chart():
    charts = request.files.getlist("files")
    base_cells = [chart.filename for chart in charts if chart.filename.endswith(".000")]
    if len(base_cells) > 1:
        return jsonify({"status":"error","message":"Multiple base cells was provided"}) , 500
    base_cell = base_cells[0]

    tmpdir = Path(tempfile.mkdtemp())
    for chart in charts:
        chart.save(tmpdir / chart.filename)

    manager.add(str(tmpdir / base_cell))

    shutil.rmtree(tmpdir)
    return jsonify({
        "status":"success",
        "message":"charts was uploaded"
    })

@app.route("/encm/api/charts/remove",methods=["DELETE"])
def delete_chart():
    enc = request.json["enc"]
    try:
        manager.remove(enc)
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
    

@app.route("/",methods=["GET"])
@app.route("/encm",methods=["GET"])
def index():
    return render_template("encm.html")

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080)