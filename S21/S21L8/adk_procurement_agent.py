"""Google ADK: a procurement agent (Gemini) that delegates stock questions to the A2A inventory agent, and is itself
exposed over A2A with to_a2a(). Needs GOOGLE_API_KEY (Gemini API) or Vertex AI settings.
uvicorn adk_procurement_agent:a2a_app --port 8001      (inventory_agent.py must be running on port 9999)"""
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import LlmAgent
from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH, RemoteA2aAgent

inventory = RemoteA2aAgent(
    name="inventory",
    description="PaddyMaddy warehouse: checks and reserves IT equipment stock.",
    agent_card=f"http://127.0.0.1:9999{AGENT_CARD_WELL_KNOWN_PATH}",       # discovered from its Agent Card
)

root_agent = LlmAgent(
    name="procurement",
    model="gemini-3.8-flash",
    description="Handles equipment requests for new joiners.",
    instruction=("You handle equipment requests. For stock questions or reservations, delegate to the inventory agent. "
                 "Confirm the SKU, the quantity and the request number before you reserve."),
    sub_agents=[inventory],
)

a2a_app = to_a2a(root_agent, port=8001)          # this ADK agent now has its own Agent Card and A2A endpoint
