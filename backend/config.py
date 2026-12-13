"""Configuration defaults and environment bindings for SoloVC."""

from pathlib import Path
import os

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = Path(os.getenv("SOLOVC_DB_PATH", str(DATA_DIR / "solovc.db")))
LAST30DAYS_SCRIPT = (
    ROOT_DIR
    / "integrations"
    / "last30days-skill"
    / "skills"
    / "last30days"
    / "scripts"
    / "last30days.py"
)

DEFAULT_SETTINGS = {
    "scheduler_enabled": True,
    "scheduler_interval_hours": 12,
    "auto_vet_top_n": 3,
    "llm_provider": os.getenv("SOLOVC_LLM_PROVIDER", "local"),  # local | openai | anthropic | gemini | ollama
    "llm_model": os.getenv("SOLOVC_LLM_MODEL", "gpt-4o-mini"),
    "llm_api_key": os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY") or os.getenv("GEMINI_API_KEY") or "",
    "ollama_base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
    "sources": {
        "hackernews": True,
        "reddit_web": True,
        "producthunt": True,
        "review_gaps": True,
        "news_trends": True,
        "github_signals": True,
        "high_edge": True,
        "fear_lowtech": True,
        "last30days": False,  # Optional deep social sweep via last30days-skill
    },
    "custom_queries": [
        "looking for a tool to automate",
        "would pay for software",
        "manual spreadsheet process hate",
        "AI agency solo founder profitable",
        "alternative to overpriced SaaS",
        "OnlyFans creator management agency automation tool",
        "Polymarket sportsbook +EV arbitrage bot",
        "high-risk merchant processor ISO residuals",
        "expired domain affiliate SEO high CPA",
        "pay per call lead gen rank and rent",
        "surplus funds unclaimed property recovery",
    ],
    "subreddits": [
        "SaaS",
        "Entrepreneur",
        "smallbusiness",
        "affiliatemarketing",
        "juststart",
        "algobetting",
        "Polymarket",
        "OnlyFansAdvice",
        "sweatystartup",
        "Flipping",
    ],
    "policy_mode": "unbiased_commercial",  # Strictly analytical, zero moralizing
}
