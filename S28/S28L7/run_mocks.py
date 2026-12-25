"""Start the three local mock systems at once (Ctrl+C stops them):
   ServiceNow Table API  http://127.0.0.1:8081   (basic auth paddy.admin / change-me-locally)
   SAP OData V2          http://127.0.0.1:8082   (any APIKey header)
   Salesforce REST       http://127.0.0.1:8083   (client id paddymaddy-local-client / secret change-me-locally)
"""
import os
import sys
import threading
import time

import uvicorn

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mocks"))
PORT = int(os.getenv("MOCK_BASE_PORT", "8081"))


def serve(app_path: str, port: int):
    uvicorn.Server(uvicorn.Config(app_path, host="127.0.0.1", port=port, log_level="warning")).run()


if __name__ == "__main__":
    for i, name in enumerate(["mock_servicenow:app", "mock_sap_odata:app", "mock_salesforce:app"]):
        threading.Thread(target=serve, args=(name, PORT + i), daemon=True).start()
    print(f"Mocks running: ServiceNow :{PORT}  SAP :{PORT + 1}  Salesforce :{PORT + 2}  (Ctrl+C to stop)", flush=True)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
