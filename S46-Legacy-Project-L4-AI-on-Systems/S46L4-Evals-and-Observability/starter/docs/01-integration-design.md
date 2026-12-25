# Cross-system agent: integration design (support desk of Acme Retail (sample))

Goal: support agents ask one assistant about a customer's orders, warranties and incidents across SAP S/4HANA,
ServiceNow and a legacy SOAP warranty service; the assistant may also open or update incidents after a person approves.

## Systems and access (least privilege, config/service-accounts.yaml)
| System | Interface | Service account | May read | May write |
|---|---|---|---|---|
| ServiceNow | Table API (REST) | svc_fde_agent (roles snc_platform_rest_api_access, itil; no admin) | incident (listed fields), sys_user (name only) | incident: create; work_notes only; and only with ALLOW_WRITES=true |
| SAP S/4HANA | OData v2: API_SALES_ORDER_SRV, API_BUSINESS_PARTNER | communication user (sandbox: personal API key) | A_SalesOrder, A_BusinessPartner (name, block flag) | nothing (sandbox is read-only) |
| Warranty service | SOAP 1.1 (warranty.wsdl) | svc_warranty_reader | GetWarranty | nothing |

## MCP servers
One server per system (servers/*.py), each with read tools marked read-only and write tools marked as writes, a
token-bucket rate limit (config/limits.yaml) and a call log. Hosts (an IDE, the LangGraph agent) start them over stdio.

## Lab vs real systems
| Lab (this repository) | Real |
|---|---|
| mocks/mock_servicenow.py on port 9971 | A ServiceNow PDI (availability not guaranteed; inactive PDIs are reclaimed) |
| mocks/mock_sap_odata.py on port 9972 | https://sandbox.api.sap.com/s4hanacloud with your API key (read-only) |
| mocks/mock_soap_warranty.py on port 9973 | The client's warranty service |
