# Semana 4 — Tarea: Entrega continua con controles y evidencia operativa

## 1. Resultados de los tres escenarios

Los tres escenarios se ejecutaron en GitHub Actions utilizando **exactamente la misma imagen Docker** sin reconstruirla (`ghcr.io/miveniox/encalada_mike_tarea4@sha256:5c3214796121992a2f852fa4cde54bc5922e588ee2cf7c9b5e2f2aaa961bfb0c`), cambiando únicamente la variable de entorno `LIMITE_PEDIDOS` del contenedor:

| Escenario | `LIMITE_PEDIDOS` configurado | Límite observado | Solicitudes (`/salud` / `/pedidos/limite`) | Errores | Tasa de errores | Latencia p90 | Decisión | Resultado esperado |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Inicial** | `5` | `5` | `20` (`10` / `10`) | `0` | `0.0 %` | `0.61 ms` | `ACEPTADA` | Correcto |
| **Problemático** | `20` | `20` | `20` (`10` / `10`) | `10` (`0` / `10`) | `50.0 %` | `0.77 ms` | `RECHAZADA` | Incorrecto (fallo detectado) |
| **Recuperado** | `5` | `5` | `20` (`10` / `10`) | `0` | `0.0 %` | `0.60 ms` | `ACEPTADA` | Correcto |

- **Detección del problema:** En el escenario **Problemático** (`LIMITE_PEDIDOS=20`), todas las solicitudes a `/salud` respondieron correctamente (`0` errores), pero las `10` solicitudes a `/pedidos/limite` devolvieron `20` en lugar de `5`, elevando la tasa de errores al `50.0 %` y haciendo fallar el workflow de GitHub Actions.
- **Recuperación sin reconstruir:** En el escenario **Recuperado**, se corrigió únicamente la configuración (`LIMITE_PEDIDOS=5`) manteniendo el mismo digest `sha256`, logrando nuevamente `0.0 %` de errores y `0.60 ms` de latencia `p90`.

---

- **Escenario Inicial (`LIMITE_PEDIDOS=5`):** `https://github.com/Miveniox/Encalada_Mike_Tarea4/actions/runs/50431769565`
- **Escenario Problemático (`LIMITE_PEDIDOS=20`):** `https://github.com/Miveniox/Encalada_Mike_Tarea4/actions/runs/50432101072`
- **Escenario Recuperado (`LIMITE_PEDIDOS=5`):** `https://github.com/Miveniox/Encalada_Mike_Tarea4/actions/runs/50432350170`


## 2. Análisis de vulnerabilidades con Trivy

### Análisis de vulnerabilidades (`HIGH,CRITICAL`)
- **Resumen:** Se detectó `0` vulnerabilidades en paquetes Python (`pip-25.0.1`) y `60` hallazgos `HIGH` (`0` `CRITICAL`) en el sistema base `debian 13.8` (`11` ocurrencias / `5` CVEs con corrección disponible `fixed` y `49` aún sin parche).
- **Hallazgo relevante:** `CVE-2026-136270` (`HIGH`, `fixed`) en `libc6` y `libc-bin` (`glibc`, `2.41-12+deb13u5` → `2.41-12+deb13u6`), que permite **escalada de privilegios** en programas `AT_SECURE` mediante `OUTPUT_CHARSET`. Aunque el contenedor ejecuta como usuario no-root (`USER 10001:10001`), afecta a la biblioteca base compartida por todos los procesos.

### Acción recomendada
- Actualizar la imagen base `python:3.12-slim` (o aplicar `apt-get update && apt-get upgrade -y`) en el próximo ciclo de construcción para actualizar `glibc` a una versión mayor o igual a `2.41-12+deb13u6`, corrigiendo simultáneamente los otros `4` CVEs `HIGH` con parche (`openssl`, `libzstd1` y `shadow-utils`), y mantener el escaneo automatizado con Trivy en [`.github/workflows/deploy-app.yml`](.github/workflows/deploy-app.yml).

---

