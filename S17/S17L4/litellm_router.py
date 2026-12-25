"""The same idea with LiteLLM, a widely used open-source library that wraps 100+ providers behind one
OpenAI-style call, with retries and fallbacks built in. Runs offline here with mock_response."""
from importlib.metadata import version

import litellm
from litellm import Router

MESSAGES = [{"role": "user", "content": "What is the status of INC0010002?"}]


def router(offline: bool = True) -> Router:
    mock = (lambda v: {"mock_response": v}) if offline else (lambda v: {})
    return Router(
        model_list=[
            {"model_name": "triage-primary", "litellm_params": {"model": "openai/gpt-6.2-sol", "api_key": "os.environ/OPENAI_API_KEY", **mock(Exception("503 overloaded"))}},
            {"model_name": "triage-backup", "litellm_params": {"model": "anthropic/claude-haiku-5-5", "api_key": "os.environ/ANTHROPIC_API_KEY",
                                                               **mock("INC0010002 is priority 2 and in progress (answer from the backup model).")}},
        ],
        fallbacks=[{"triage-primary": ["triage-backup"]}], num_retries=1, retry_after=0)


if __name__ == "__main__":
    litellm.suppress_debug_info = True
    r = router().completion(model="triage-primary", messages=MESSAGES)
    print(f"litellm {version('litellm')}: answered by {r.model}: {r.choices[0].message.content}")
