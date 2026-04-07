

import os
from dotenv import load_dotenv

load_dotenv()

# ══════════════════════════════════════════════════════════════════════════════
# 1. API KEYS & MODEL ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════

# OpenAI — GPT-5 agent
OPENAI_API_KEY  = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL    = os.getenv("OPENAI_MODEL", "gpt-5")           # swap to "gpt-5" when available
OPENAI_TEMP     = float(os.getenv("OPENAI_TEMP", "0.15"))       # lower = more deterministic

# DeepSeek — reasoning agent (OpenAI-compatible endpoint)
DEEPSEEK_API_KEY  = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL    = os.getenv("DEEPSEEK_MODEL", "deepseek-reasoner")
DEEPSEEK_TEMP     = float(os.getenv("DEEPSEEK_TEMP", "0.15"))

# Revision LLM — used by revision_node (can be a cheaper model)
REVISION_MODEL  = os.getenv("REVISION_MODEL", "gpt-4o-mini")
REVISION_TEMP   = float(os.getenv("REVISION_TEMP", "0.1"))

# Tiebreaker LLM — optional 3rd model when agents cannot agree after MAX_RETRIES
TIEBREAKER_ENABLED   = os.getenv("TIEBREAKER_ENABLED", "false").lower() == "true"
TIEBREAKER_MODEL     = os.getenv("TIEBREAKER_MODEL", "gpt-4o")

# ══════════════════════════════════════════════════════════════════════════════
# 2. TRADING PARAMETERS
# ══════════════════════════════════════════════════════════════════════════════

# Primary symbol — can be overridden at runtime via main.py argument
TICKER          = os.getenv("TICKER", "AAPL").strip().upper()

# Watchlist — list of tickers to cycle through in multi-ticker mode
# Set via .env as a comma-separated string: WATCHLIST=AAPL,MSFT,TSLA
_watchlist_env  = os.getenv("WATCHLIST", "")
WATCHLIST       = [t.strip() for t in _watchlist_env.split(",") if t.strip()] or [TICKER]

# Market data fetch parameters (yfinance)
DATA_PERIOD     = os.getenv("DATA_PERIOD", "6mo")    # lookback window for OHLCV fetch
DATA_INTERVAL   = os.getenv("DATA_INTERVAL", "1d")   # bar size: 1m, 5m, 15m, 1h, 1d

# ══════════════════════════════════════════════════════════════════════════════
# 3. AGENT CONSENSUS PARAMETERS
# ══════════════════════════════════════════════════════════════════════════════

# Maximum rounds of re-deliberation before the system forces a HOLD decision
MAX_RETRIES     = int(os.getenv("MAX_RETRIES", "3"))

# Minimum confidence score (0–1) an agent must report to allow BUY or SELL
# Proposals below this threshold are automatically downgraded to HOLD
MIN_CONFIDENCE  = float(os.getenv("MIN_CONFIDENCE", "0.45"))

# If True, DeepSeek receives GPT's proposal as context (asymmetric deliberation)
# Set to False for fully independent parallel reasoning
SHARE_PROPOSALS = os.getenv("SHARE_PROPOSALS", "true").lower() == "true"

# ══════════════════════════════════════════════════════════════════════════════
# 4. RISK MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════

# Maximum loss per trade as a fraction of total portfolio value
RISK_PCT        = float(os.getenv("RISK_PCT", "0.02"))      # 2% default

# ATR multiplier for stop-loss distance
# Stop distance = ATR_MULTIPLIER × ATR(ATR_PERIOD)
ATR_MULTIPLIER  = float(os.getenv("ATR_MULTIPLIER", "1.5"))
ATR_PERIOD      = int(os.getenv("ATR_PERIOD", "14"))

# Maximum number of simultaneously open positions
MAX_POSITIONS   = int(os.getenv("MAX_POSITIONS", "5"))

# Maximum single-position size as fraction of portfolio (hard cap)
MAX_POSITION_PCT = float(os.getenv("MAX_POSITION_PCT", "0.20"))   # 20%

# Daily loss circuit-breaker — halt all trading if realised P&L drops below this
# Expressed as a fraction of portfolio (negative = loss)
DAILY_LOSS_LIMIT = float(os.getenv("DAILY_LOSS_LIMIT", "-0.05"))  # -5%

# Portfolio value — used for position sizing; replace with live account query in production
PORTFOLIO_VALUE  = float(os.getenv("PORTFOLIO_VALUE", "10000.0"))

# ══════════════════════════════════════════════════════════════════════════════
# 5. PDF INGESTION PARAMETERS
# ══════════════════════════════════════════════════════════════════════════════

# Directory where strategy PDFs are stored — drop files here, no code change needed
PDF_DIR         = os.getenv("PDF_DIR", "strategy_pdfs")

# Text chunk size in characters; controls granularity of semantic search
CHUNK_SIZE      = int(os.getenv("CHUNK_SIZE", "512"))

# Minimum chunk length — discard chunks shorter than this (usually headers/footers)
CHUNK_MIN_LEN   = int(os.getenv("CHUNK_MIN_LEN", "60"))

# Number of PDF chunks retrieved per semantic search query (per agent call)
TOP_K_CHUNKS    = int(os.getenv("TOP_K_CHUNKS", "8"))

# Sentence-transformer model used for embedding PDF chunks and search queries
# Alternatives: "all-mpnet-base-v2" (better quality, slower)
#               "paraphrase-MiniLM-L3-v2" (faster, lower quality)
EMBED_MODEL     = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")

# ══════════════════════════════════════════════════════════════════════════════
# 6. STRATEGY STORE & REVISION PARAMETERS
# ══════════════════════════════════════════════════════════════════════════════

# Path to the persisted JSON strategy store
STORE_PATH      = os.getenv("STORE_PATH", "strategy_store.json")

# Confidence adjustment per winning trade (conservative growth)
CONFIDENCE_WIN_DELTA  = float(os.getenv("CONFIDENCE_WIN_DELTA", "0.05"))

# Confidence adjustment per losing trade (gradual erosion — negative value)
CONFIDENCE_LOSS_DELTA = float(os.getenv("CONFIDENCE_LOSS_DELTA", "-0.10"))

# Strategies with confidence below this are flagged "inactive"
# They remain visible to agents as historical context but are not acted upon
CONFIDENCE_INACTIVE_THRESHOLD = float(os.getenv("CONFIDENCE_INACTIVE_THRESHOLD", "0.20"))

# After this many consecutive losses on a strategy, trigger a forced revision
CONSECUTIVE_LOSS_TRIGGER = int(os.getenv("CONSECUTIVE_LOSS_TRIGGER", "3"))

# Maximum number of strategies stored (oldest low-confidence entries pruned)
MAX_STRATEGIES  = int(os.getenv("MAX_STRATEGIES", "50"))

# ══════════════════════════════════════════════════════════════════════════════
# 7. PERSISTENCE & CHECKPOINTING
# ══════════════════════════════════════════════════════════════════════════════

# SQLite database for LangGraph state checkpointing
# Enables graph replay and recovery after crashes
CHECKPOINT_DB   = os.getenv("CHECKPOINT_DB", "checkpoints.db")

# Append-only trade log (one JSON object per line)
TRADE_LOG_PATH  = os.getenv("TRADE_LOG_PATH", "trade_log.jsonl")

# ══════════════════════════════════════════════════════════════════════════════
# 8. SCHEDULER PARAMETERS
# ══════════════════════════════════════════════════════════════════════════════

# Timezone for the scheduler (should match the exchange timezone)
SCHEDULER_TZ    = os.getenv("SCHEDULER_TZ", "America/New_York")

# Time to run the agent each trading day (HH:MM, 24-hour)
# Default: 09:31 — one minute after NYSE market open
RUN_HOUR        = int(os.getenv("RUN_HOUR", "9"))
RUN_MINUTE      = int(os.getenv("RUN_MINUTE", "31"))

# Days of the week to run (APScheduler cron syntax)
RUN_DAYS        = os.getenv("RUN_DAYS", "mon-fri")

# If True, also run a second pass at market close to log end-of-day P&L
RUN_AT_CLOSE    = os.getenv("RUN_AT_CLOSE", "false").lower() == "true"
CLOSE_HOUR      = int(os.getenv("CLOSE_HOUR", "15"))
CLOSE_MINUTE    = int(os.getenv("CLOSE_MINUTE", "55"))

# ══════════════════════════════════════════════════════════════════════════════
# 9. LOGGING & OBSERVABILITY
# ══════════════════════════════════════════════════════════════════════════════

# Log level: DEBUG | INFO | WARNING | ERROR
LOG_LEVEL       = os.getenv("LOG_LEVEL", "INFO")

# If True, print full agent prompts to stdout (useful for debugging PDF grounding)
DEBUG_PROMPTS   = os.getenv("DEBUG_PROMPTS", "false").lower() == "true"

# If True, stream each node's output as it completes rather than waiting for END
STREAM_NODES    = os.getenv("STREAM_NODES", "false").lower() == "true"

# ══════════════════════════════════════════════════════════════════════════════
# 10. BROKER CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

# Supported: "paper" (print only) | "alpaca" | "ibkr"
BROKER = os.getenv("BROKER", "paper")

# Alpaca credentials (used when BROKER=alpaca)
ALPACA_API_KEY  = os.getenv("ALPACA_API_KEY", "")
ALPACA_SECRET   = os.getenv("ALPACA_SECRET", "")
ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")  # paper default

# Interactive Brokers (used when BROKER=ibkr)
IBKR_HOST       = os.getenv("IBKR_HOST", "127.0.0.1")
IBKR_PORT       = int(os.getenv("IBKR_PORT", "7497"))          # 7497 = TWS paper, 7496 = live
IBKR_CLIENT_ID  = int(os.getenv("IBKR_CLIENT_ID", "1"))

# ══════════════════════════════════════════════════════════════════════════════
# 11. VALIDATION (runs on import — catches misconfiguration early)
# ══════════════════════════════════════════════════════════════════════════════

def _validate():
    errors = []

    if not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY is not set in .env")
    if not DEEPSEEK_API_KEY:
        errors.append("DEEPSEEK_API_KEY is not set in .env")
    if not (0 < RISK_PCT <= 0.10):
        errors.append(f"RISK_PCT={RISK_PCT} is outside the safe range (0, 0.10]")
    if not (0 < MIN_CONFIDENCE <= 1.0):
        errors.append(f"MIN_CONFIDENCE={MIN_CONFIDENCE} must be between 0 and 1")
    if MAX_RETRIES < 1:
        errors.append(f"MAX_RETRIES={MAX_RETRIES} must be at least 1")
    if BROKER not in ("paper", "alpaca", "ibkr"):
        errors.append(f"BROKER='{BROKER}' is not a recognised value (paper | alpaca | ibkr)")
    if BROKER == "alpaca" and not ALPACA_API_KEY:
        errors.append("BROKER=alpaca but ALPACA_API_KEY is not set")
    if not os.path.isdir(PDF_DIR):
        errors.append(f"PDF_DIR='{PDF_DIR}' does not exist — create the directory and add PDFs")

    if errors:
        msg = "\n".join(f"  [config error] {e}" for e in errors)
        raise EnvironmentError(f"\nConfiguration errors detected:\n{msg}\n")

_validate()
