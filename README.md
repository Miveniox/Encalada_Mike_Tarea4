# Semana 3 — S3- Tarea: Imagen de contenedor y despliegue controlado

## Imágenes publicadas en GHCR

El workflow [.github/workflows/ci.yml](.github/workflows/ci.yml) construye y valida la imagen en `comprobar_imagen` (probando `/salud` y `/pedidos/limite`), la exporta sin reconstruirla y la publica en GHCR en `publicar_imagen` identificada por su digest `sha256`:

| Versión | Etiqueta | Digest SHA256 |
| --- | --- | --- |
| `1.0` | `ghcr.io/miveniox/encalada_mike_tarea3:stable-1.0-b36eb6a747e2-50205611179-1` | `ghcr.io/miveniox/encalada_mike_tarea3@sha256:44b108307e232988e7af073bac530161b3016eee27092a9307413c628937163a` |
| `2.0` | `ghcr.io/miveniox/encalada_mike_tarea3:stable-2.0-c8d60fff3cc3-50205951076-1` | `ghcr.io/miveniox/encalada_mike_tarea3@sha256:13d3de65b329d80b2afd90bc4a1878548cb44fbea45c40aff272ac59cc1ffd52` |

## Resultados antes y después de la recuperación

Se ejecutaron simultáneamente los contenedores `portal-dev` (puerto `8081`) y `portal-test` (puerto `8082`) a partir de los digests publicados en GHCR, recuperando únicamente `test` a `v1.0` sin reconstruir la imagen ni modificar `dev`:

| Escenario | Desarrollo (`dev`, puerto `8081`) | Pruebas (`test`, puerto `8082`) |
| --- | --- | --- |
| **Inicial** | `v2.0` — `5` pedidos configurados (`LIMITE_PEDIDOS=5`) | `v2.0` — `20` pedidos predeterminados |
| **Recuperación** | `v2.0` — `5` pedidos configurados (`LIMITE_PEDIDOS=5`) | `v1.0` — `10` pedidos predeterminados |


## Enlaces a las ejecuciones de publicación en GitHub Actions

- **Publicación versión `1.0`:** `https://github.com/Miveniox/Encalada_Mike_Tarea3/actions/runs/50205611179`
- **Publicación versión `2.0`:** `https://github.com/Miveniox/Encalada_Mike_Tarea3/actions/runs/50205951076`

---
