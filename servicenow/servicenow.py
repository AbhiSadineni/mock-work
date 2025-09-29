from servicenow.servicenow_interface import SerivceNowInterface
from logger import get_logger
import httpx


class ServiceNow(SerivceNowInterface):
    def __init__(self, instance: str, user: str, password: str, webhook_url: str, payload: dict[str, str]):
        self.logger = get_logger("service_now")
        self.instance = instance
        self.user = user 
        self.password = password
        self.webhook_url = webhook_url
        self.base_url = f"https://{self.instance}.service-now.com/api/now/table/sys_script" 
        self.payload = payload

    async def create_business_rule(self) -> dict[str, str]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.base_url,
                auth=(self.user, self.password),
                headers={"Content-Type": "application/json", "Accept": "application/json"},
                json=self.payload
            )
            if response.status_code != 201:
                self.logger.error(f"Failed to create busines rule: {str(response.status_code)} {str(response.text)}")
                raise Exception(f"Failed to create business rule: {str(response.status_code)} {str(response.text)}") 
            sys_id = response.json()["result"]["sys_id"]
            self.logger.info("Created business rule: %s", sys_id)
            return response.json() 

if __name__ == "__main__":
    import asyncio

    INSTANCE = "dev268607"
    USER = "admin"
    PASSWORD = "rJdu@yY8L3%P"
    WEBHOOK_URL = "https://8zf3hp0s-8000.inc1.devtunnels.ms/servicenow"
    script = f"""(function executeRule(current, previous /*null when async*/) {{
        try {{
            var instanceId = gs.getProperty('instance_name'); // instance identifier
            var r = new sn_ws.RESTMessageV2();
            r.setEndpoint('{WEBHOOK_URL}');
            r.setHttpMethod('post');

            // Build payload dynamically, handle nulls for delete events
            var payload = {{
                instance_id: instanceId,
                table: current.getTableName(),
                sys_id: current.sys_id ? current.sys_id.toString() : '',
                number: current.number ? current.number.toString() : '',
                state: current.state ? current.state.getDisplayValue() : '',
                short_description: current.short_description ? current.short_description.toString() : '',
                updated_by: current.sys_updated_by ? current.sys_updated_by.toString() : '',
                updated_on: current.sys_updated_on ? current.sys_updated_on.toString() : '',
                operation: current.operation()  // INSERT, UPDATE, DELETE
            }};

            r.setRequestHeader("Content-Type", "application/json");
            r.setRequestBody(JSON.stringify(payload));
            var response = r.execute();

            gs.info("Webhook sent. Status: " + response.getStatusCode());
        }} catch (ex) {{
            gs.error("Webhook failed: " + ex.message);
        }}
    }})(current, previous);"""


    payload= {
        "name": "abhihook",
        "collection": "incident", # target table (Incident)
        "when": "after",
        "active": "true",           
        "action_insert": "true",    
        "action_update": "true",    
        "action_delete": "true",    
        "advanced": "true",         
        "script": script
    }
    myinstance = ServiceNow(INSTANCE, USER, PASSWORD, WEBHOOK_URL, payload)
    asyncio.run(myinstance.create_business_rule())