# Detección de Enumeración IDOR con Wazuh SIEM

Implementación de una regla de correlación temporal en **Wazuh** para detectar intentos de enumeración secuencial sobre un endpoint vulnerable a **IDOR (Insecure Direct Object Reference)** mediante la ingesta de logs HTTP de una aplicación local en Windows.

---

## 1. Contexto y Objetivo
Las vulnerabilidades **IDOR** permiten a un atacante acceder a recursos de otros usuarios manipulando identificadores predecibles (como códigos de seguimiento o IDs numéricos). Cuando un atacante automatiza el barrido de estos identificadores, genera un patrón característico: **múltiples peticiones en un corto período de tiempo hacia un mismo endpoint**, combinando respuestas `200 OK` con códigos `403 Forbidden` o `404 Not Found`.

**Objetivo del laboratorio:**
1. Configurar la recolección de logs de aplicación (`access.log`) desde un endpoint Windows hacia Wazuh Manager.
2. Diseñar reglas personalizadas de detección en capas (evento base + correlación por frecuencia y ventana de tiempo).
3. Validar la generación de alertas de severidad alta en **Wazuh Discover** y documentar escenarios de falsos positivos y mejoras de ingeniería de detección.

---

## 2. Arquitectura del Laboratorio

* **SIEM / Wazuh Manager:** Máquina Virtual Linux (`192.168.100.40`).
* **Endpoint Monitoreado:** Host Windows con Agente Wazuh activo leyendo el archivo local `access.log` mediante `<localfile>` (`log_format`: `syslog`).
* **Aplicación Web (`server.py`):** Servicio local en Python que expone el endpoint `/tracking` y registra cada petición con timestamp, IP origen, ruta, código consultado, código de estado HTTP y User-Agent.
* **Simulador de Ataque (`simular_enumeracion.py`):** Script automatizado que realiza consultas secuenciales sobre distintos valores del parámetro `codigo`.

![Estado del Agente Windows en Wazuh Dashboard](foto)

---

## 3. Evidencia en Logs (`access.log`)

Durante la simulación de barrido sobre `/tracking`, la aplicación registra líneas con el siguiente formato plano:

```text
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100454 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100455 | status=200 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100456 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100457 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
