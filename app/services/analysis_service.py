"""Call LLM to produce analysis and tweet text from HourlySummary."""
from app.clients.openai_client import OpenAIClient
from app.logger import get_logger
from app.models.summary_models import HourlySummary
from app.models.tweet_models import LLMAnalysisResult
from app.prompts.tweet_analysis_prompt import get_system_prompt, build_user_prompt

logger = get_logger(__name__)


class AnalysisService:
    """Generate LLMAnalysisResult from HourlySummary."""

    def __init__(self, openai_client: OpenAIClient | None = None):
        self.client = openai_client or OpenAIClient()

    def analyze(self, summary: HourlySummary) -> LLMAnalysisResult:
        """Call OpenAI with summary and return structured analysis."""
        system_prompt = get_system_prompt()
        user_prompt = build_user_prompt(summary)
        return self.client.analyze(system_prompt, user_prompt)
