# Calling a SOAP Service and Mapping Legacy Data for AI: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start the service

```bash
python soap_server.py --port 8085
```

## 2. Call and map (second terminal)

```bash
python call_soap.py http://127.0.0.1:8085/ar?wsdl 0001000101
python call_soap.py http://127.0.0.1:8085/ar?wsdl 0009999999
python -m zeep http://127.0.0.1:8085/ar?wsdl
python map_for_ai.py http://127.0.0.1:8085/ar?wsdl
```

## 3. Tests

```bash
pytest -q
```
