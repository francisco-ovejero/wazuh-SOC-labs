import logging
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)

log = logging.getLogger("werkzeug")
log.setLevel(logging.ERROR)

# Configura la escritura de logs en un archivo de texto plano
logging.basicConfig(
    filename="access.log",
    level=logging.INFO,
    format="%(message)s",
)

# Base de datos fictcia con estado, código postal, nombre y dirección de ejemplo
ENVIOS_FICTICIOS = {
    "100450": {
        "estado": "En reparto",
        "destinatario": "Lucía ",
        "direccion": "Av. Cabildo, CABA",
        "cp": "1426",
    },
    "100451": {
        "estado": "Despachado",
        "destinatario": "Francisco",
        "direccion": "Calle Falsa, Quilmes",
        "cp": "1611",
    },
    "100452": {
        "estado": "Entregado",
        "destinatario": "Martín",
        "direccion": "San Martín, San Isidro",
        "cp": "1642",
    },
}


@app.route("/tracking", methods=["GET"])
def tracking():
    codigo = request.args.get("codigo", "")
    ip_origen = request.remote_addr
    user_agent = request.headers.get("User-Agent", "Desconocido")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not codigo:
        status = 400
        logging.info(
            f'{timestamp} | ip={ip_origen} | path=/tracking | codigo=NONE | status={status} | ua="{user_agent}"'
        )
        return jsonify({"error": "Falta el parametro codigo"}), status

    envio = ENVIOS_FICTICIOS.get(codigo)
    if not envio:
        status = 404
        logging.info(
            f'{timestamp} | ip={ip_origen} | path=/tracking | codigo={codigo} | status={status} | ua="{user_agent}"'
        )
        return jsonify({"error": "Envio no encontrado"}), status

    status = 200
    logging.info(
        f'{timestamp} | ip={ip_origen} | path=/tracking | codigo={codigo} | status={status} | ua="{user_agent}"'
    )
    return jsonify({
        "codigo": codigo,
        "estado": envio["estado"],
        "destinatario": envio["destinatario"],
        "direccion": envio["direccion"],
    }), status


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
