# Detección de Enumeración IDOR | Wazuh SIEM

Implementación de una regla de correlación temporal en **Wazuh** para detectar intentos de enumeración secuencial sobre un endpoint vulnerable a **IDOR (Insecure Direct Object Reference)** mediante la ingesta de logs HTTP de una aplicación local en Windows.

---

## 1. Contexto y Objetivo
Las vulnerabilidades **IDOR** (A01:2021 – Broken Access Control | CWE-639) permiten a un atacante acceder a recursos de otros usuarios manipulando identificadores predecibles (como códigos de seguimiento o IDs numéricos). Cuando un atacante automatiza el barrido de estos identificadores, genera un patrón característico: **múltiples peticiones en un corto período de tiempo hacia un mismo endpoint**, combinando respuestas `200 OK` con códigos `403 Forbidden` o `404 Not Found`.

**Objetivo del laboratorio:**
1. Configurar la recolección de logs de aplicación (`access.log`) desde un endpoint Windows hacia Wazuh Manager.
2. Diseñar reglas personalizadas de detección en capas (evento base + correlación por frecuencia y ventana de tiempo).
3. Validar la generación de alertas de severidad alta en **Wazuh Discover** y mejorar ingeniería de detección.

---

## 2. Arquitectura del Laboratorio

* **SIEM / Wazuh Manager:** Máquina Virtual Linux (`192.168.100.40`).
* **Endpoint Monitoreado:** Host Windows con Agente Wazuh activo leyendo el archivo local `access.log` mediante `<localfile>` (`log_format`: `syslog`).
* **Aplicación Web (`server.py`):** Servicio local en Python que expone el endpoint `/tracking` y registra cada petición con timestamp, IP origen, ruta, código consultado, código de estado HTTP y User-Agent.
    * [/src/server.py](https://github.com/francisco-ovejero/wazuh-SOC-labs/blob/main/idor-enumeration-detection/src/server.py)
* **Simulador de Ataque (`simular_enumeracion.py`):** Script automatizado que realiza consultas secuenciales sobre distintos valores del parámetro `codigo`.
    * [/src/simular_enumeracion.py](https://github.com/francisco-ovejero/wazuh-SOC-labs/blob/main/idor-enumeration-detection/src/simular_enumeracion.py)

<p align="center">
<img width="800" height="350" alt="wazuh-agent state" src="https://github.com/francisco-ovejero/wazuh-SOC-labs/blob/main/idor-enumeration-detection/pictures/wazuh-agent%20state.png" />
</p>

---

## 3. Evidencia en Logs (`access.log`)

Durante la simulación de barrido sobre `/tracking`, la aplicación registra líneas con el siguiente formato plano:

```text
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100454 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100455 | status=200 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100456 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
2026-12-09 14:56:48 | ip=127.0.0.1 | path=/tracking | codigo=100457 | status=404 | ua="Mozilla/5.0 (Lab-Enumeration-Sim/1.0)"
```

**Puntos clave:**
* Múltiples consultas hacia `/tracking` en cortos intervalos de tiempo.
* Variación secuencial del campo `codigo`.
* Mezcla de respuestas `200` con `403` o `404`.

---

## 4. Reglas personalizadas en Wazuh (`local_rules.xml`)
Para que Wazuh capte y muestre los eventos, se configuró una detección en dos etapas dentro del grupo `local,idor_lab,web,`:

1. Regla `100010`: Identifica cada acceso individual al endpoint `/tracking` mediante `<match>/tracking</match>`.
2. Regla `100011`: Correlaciona la regla `100010` y dispara una alerta cuando se producen 5 coincidencias en un lapso de 10 segundos.

```xml
<group name="local,idor_lab,web,">

  <!-- Detecta cada consulta individual al endpoint /tracking -->
  <rule id="100010" level="3">
    <match>/tracking</match>
    <description>Acceso individual al endpoint /tracking detectado</description>
  </rule>

  <!-- Correlaciona y dispara alerta ante ráfagas de enumeración IDOR -->
  <rule id="100011" level="10" frequency="5" timeframe="10">
    <if_matched_sid>100010</if_matched_sid>
    <description>Posible enumeración IDOR detectada en /tracking</description>
  </rule>

</group>
```

Archivo con reglas creadas: [rules/local_rules.xml](https://github.com/francisco-ovejero/wazuh-SOC-labs/blob/main/idor-enumeration-detection/rules/local_rules.xml)

---

## 5. Validación y Evidencia en Wazuh Discover
Al ejecutar `simular_enumeracion.py`, el agente en Windows envía las nuevas líneas de `access.log` al Manager (`192.168.100.40`). Al alcanzarse el umbral de 5 eventos `100010` dentro de 10 segundos, Wazuh genera la alerta `100011` visible en Discover.

<p align="center">
<img width="800" height="400" alt="100011 log" src="https://github.com/francisco-ovejero/wazuh-SOC-labs/blob/main/idor-enumeration-detection/pictures/100011%20log.png" />
</p>


---

## 6. Mitigación
Desde una perspectiva defensiva, la detección en el SIEM acompaña a controles que deben aplicarse en la aplicación y en la capa de acceso:
* **Autorización a nivel de objeto:** Verificar en el backend que el usuario o sesión solicitante tenga permiso real sobre el código consultado antes de devolver información.
* **Segundo factor de verificación en consultas públicas**: Exigir que junto al código de seguimiento se ingrese un dato conocido únicamente por el comprador (código postal de entrega o DNI/correo electrónico). Si ambos datos no coinciden, devolver un mensaje genérico sin confirmar si el código existe.
* **Minimización de datos expuestos:** En consultas no autenticadas, ocultar la dirección exacta y el nombre completo del destinatario.
* **Identificadores no predecibles:** Reemplazar los códigos secuenciales por identificadores de alta entropía.
* **Rate Limiting:** Implementar límites de solicitudes por minuto por dirección IP y generar alertas ante patrones secuenciales de consulta
