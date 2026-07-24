import json
import os
import re
from typing import Dict

import anthropic
from log_manager import LogManager
from dotenv import load_dotenv

load_dotenv()
PROMPT_PATH = os.path.join(os.path.dirname(__file__), "incident_agent_prompt.md")


class IncidentAgent:
    def __init__(self, tools: Dict[str, callable]) -> None:
        with open(PROMPT_PATH, "r", encoding="utf-8") as f:
            self.prompt = f.read()

        self.tools = tools
        self.client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
        self.log_manager = LogManager()


    def assist(self, question: str, env_filters=None, service_filters=None, severity_filters=None, tags_filters=None) -> dict:
        correlation_id = self.log_manager.get_correlation_id()

        self.log_manager.log(
            correlation_id,
            f"tool:search -- Received assist question: {question}, environment filters: {env_filters}, "
            f"service filters: {service_filters}, severity filters: {severity_filters}, "
            f"tags filters: {tags_filters}",
        )


        search_results = self.tools["search"](
            "",
            env_filters=env_filters,
            service_filters=service_filters,
            severity_filters=severity_filters,
            tags_filters=tags_filters,
        )

        self.log_manager.log(correlation_id, f"tool:search -- Search results: {search_results}")

        result = self._invoke_llm(question, search_results)
        result["correlation_id"] = correlation_id

        self.log_manager.log(correlation_id, f"tool:llm -- LLM result: {result}")

        return result

    def _invoke_llm(self, question: str, search_results: dict) -> dict:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            return {"error": "Missing ANTHROPIC_API_KEY. Set it in .env and restart the server."}

        message_content = (
            f"{self.prompt}\n\n"
            f"Question: {question}\n\n"
            f"Search results: {search_results}"
        )

        try:
            response = self.client.messages.create(
                model=os.environ.get("MODEL"),
                max_tokens=int(os.environ.get("MAX_TOKENS")),
                messages=[
                    {"role": "user", "content": message_content}
                ],
                timeout=30.0,
            )
        except anthropic.APIError as e:
            return {"error": f"LLM call failed: {e}"}

        raw_text = response.content[0].text

        return self._parse_llm_response(raw_text)

    def _parse_llm_response(self, raw_text: str) -> dict:
        cleaned_text = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip())
        return json.loads(cleaned_text)