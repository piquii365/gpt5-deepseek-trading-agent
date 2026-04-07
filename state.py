from typing import List, Dict, Optional, TypedDict, Literal

Decision  = Literal["BUY", "SELL", "HOLD"]

class TradingState(TypedDict):
    # ── PDF layer ──────────────────────────────────
    pdf_chunks: List[str]          # raw text chunks from PDFs
    known_patterns: List[str]      # named patterns extracted by agents


    # ── Strategy layer ─────────────────────────────
    derived_strategies: List[Dict] # [{name, rules, confidence, version}]
    active_strategies: List[str]   # strategy names agents will use this run


    # ── Market data ────────────────────────────────
    ticker: str
    market_data: Dict              # OHLCV lists
    indicators: Dict               # computed from market_data


    # ── Agent layer ────────────────────────────────
    gpt_proposal: Optional[Decision]
    gpt_reasoning: Optional[str]
    gpt_strategies_used: List[str]


    deepseek_proposal: Optional[Decision]
    deepseek_reasoning: Optional[str]
    deepseek_strategies_used: List[str]


    # ── Consensus ──────────────────────────────────
    consensus: Optional[Decision]
    consensus_reasoning: Optional[str]
    retry_count: int


    # ── Execution ──────────────────────────────────
    entry_price: Optional[float]
    exit_price: Optional[float]
    trade_executed: bool
    trade_pnl: Optional[float]


    # ── Revision ───────────────────────────────────
    revision_notes: List[str]
    trade_log: List[Dict]
