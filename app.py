from flask import Flask, jsonify
from pathlib import Path
import json

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

REPORTE = BASE_DIR / "reportes" / "ubuntu_local.json"


def obtener_reporte():
    with open(REPORTE, "r", encoding="utf-8") as archivo:
        return json.load(archivo)


@app.get("/health")
def health():
    return jsonify({
        "proyecto": "PULSO",
        "status": "ok",
        "version": "1.0"
    })


@app.get("/services")
def services():
    datos = obtener_reporte()

    return jsonify(datos)


@app.get("/services/<nombre>")
def service_detail(nombre):
    datos = obtener_reporte()

    if nombre not in datos:
        return jsonify({
            "error": f"Servicio '{nombre}' no encontrado"
        }), 404

    estado = datos[nombre]

    return jsonify({
        "servicio": nombre,
        "estado": estado,
        "activo": estado == "active"
    })


@app.get("/alerts")
def alerts():
    datos = obtener_reporte()

    alertas = {}

    for servicio, estado in datos.items():
        if estado != "active":
            alertas[servicio] = estado

    return jsonify(alertas)


@app.get("/summary")
def summary():
    datos = obtener_reporte()

    activos = 0

    for estado in datos.values():
        if estado == "active":
            activos += 1

    return jsonify({
        "total": len(datos),
        "activos": activos,
        "inactivos": len(datos) - activos,
        "estado": "OK" if activos == len(datos) else "WARNING"
    })


@app.errorhandler(FileNotFoundError)
def reporte_no_encontrado(error):
    return jsonify({
        "error": "Reporte no disponible"
    }), 503


@app.errorhandler(json.JSONDecodeError)
def reporte_invalido(error):
    return jsonify({
        "error": "El reporte contiene JSON invalido"
    }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=18080)