# 🛡️ Wazuh SOC & Detection Engineering Labs

Repositorio personal de laboratorios prácticos enfocados en **Ciberseguridad Defensiva (Blue Team)**, monitoreo con **Wazuh SIEM**, desarrollo de reglas de detección y análisis de eventos de seguridad.  

**Todos los laboratorios se realizaron en ambientes controlados y con fines puramente educativos.**

## Arquitectura Base del Laboratorio

* **SIEM / Wazuh Manager:** Máquina Virtual Linux (`192.168.100.40`).
* **Endpoints monitoreados:** Máquinas virtuales o entornos locales enviando eventos y logs de aplicación hacia el Manager.
* **Enfoque de trabajo:**
  1. Reproducción controlada de escenarios o vectores de ataque/abuso.
  2. Ingesta y revisión de evidencia en logs.
  3. Escritura de reglas en Wazuh y validación de alertas en el panel.
  4. Análisis de falsos positivos, tuning y medidas de mitigación.

<p align="center">
<img width="800" alt="Wazuh Dashboard" src="https://github.com/user-attachments/assets/bbb60938-da43-4e71-b426-0ad51c880e08" />
</p>

---

## 📁 Laboratorios

* **[Detección de Enumeración IDOR](./idor-enumeration-detection/)**: Detección mediante correlación temporal (`frequency` y `timeframe`) sobre accesos repetidos al endpoint `/tracking` a partir de logs generados en Windows.

