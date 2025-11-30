# Qutical

Qutical is a nautical OWS services powered by QGIS server.

![encm_overview](docs/encm.png)

## Quickstart
```bash
docker compose up
```

### List of services:
- http://127.0.0.1:9081/encm - ENC manager endpoint
    - /encm - manager frontend
    - /encm/api/charts [GET] - list of charts
    - /encm/api/charts/add [POST] - upload ENC
    - /encm/api/charts/remove [DELETE] - remove ENC by id or name
- http://127.0.0.1:9080/ows - qgis server OWS endpoint

Supported ENC formats:
- S57