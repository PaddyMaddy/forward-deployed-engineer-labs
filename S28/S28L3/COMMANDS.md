# SAP, Salesforce and ServiceNow APIs: Catalogs, OData, Webhooks: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Start the local systems

```powershell
python run_mocks.py
```

## 2. Explore (second terminal)

```powershell
curl.exe -i 'http://127.0.0.1:8082/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?$top=1'
python explore.py sap
python explore.py salesforce
python explore.py servicenow
```

## 3. Real SAP sandbox (your key in .env)

```powershell
curl.exe -H "APIKey: $env:SAP_API_KEY" -H "Accept: application/json" 'https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?$top=3'
```

## 4. Tests

```powershell
pytest -q
```
