import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any
from app.config import get_settings
from app.models.schemas import AgentVerdict
from app.services.watsonx_service import watsonx_service

logger = logging.getLogger("needmint")


class BaseAgent(ABC):
    def __init__(self, name: str) -> None:
        self.name = name
        self.settings = get_settings()

    def run(self, context: Dict[str, Any]) -> AgentVerdict:
        """Runs agent workflow. Checks for watsonx availability, else runs deterministic fallback."""
        logger.info(f"Agent '{self.name}' starting execution...")
        
        # If watsonx is configured and not in DEMO_MODE, try LLM-based agent logic
        if watsonx_service.is_available() and not self.settings.demo_mode:
            try:
                return self._run_llm(context)
            except Exception as e:
                logger.error(f"LLM execution failed for agent '{self.name}': {e}. Falling back to deterministic.")
                
        # Deterministic rules fallback
        try:
            return self._run_deterministic(context)
        except Exception as e:
            logger.error(f"Deterministic execution failed for agent '{self.name}': {e}")
            return AgentVerdict(
                agent_name=self.name,
                verdict="error",
                confidence=0.0,
                reasoning=f"Internal agent execution failure: {e}",
                findings={},
                limitations=[str(e)]
            )

    @abstractmethod
    def _run_deterministic(self, context: Dict[str, Any]) -> AgentVerdict:
        """Deterministic fallback implementation using rules and heuristics."""
        pass

    @abstractmethod
    def _run_llm(self, context: Dict[str, Any]) -> AgentVerdict:
        """LLM-based implementation using watsonx."""
        pass
