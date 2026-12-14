import time
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:5000/tracking?codigo="

# Rango de prueba de 10 códigos seguidos
codigos_a_probar = [str(c) for c in range(100448, 100458)]

headers = {
    "User-Agent": "Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
}

for codigo in codigos_a_probar:
    url = f"{BASE_URL}{codigo}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=3) as resp:
            print(f"[{resp.status}] codigo={codigo} -> OK")
    except urllib.error.HTTPError as e:
        print(f"[{e.code}] codigo={codigo} -> Respuesta HTTP")
    except urllib.error.URLError as e:
        print(f"[ERROR] codigo={codigo} -> {e.reason}")
        break

    # Pausa corta para simular consultas rápidas sin saturar el equipo
    time.sleep(0.2)
