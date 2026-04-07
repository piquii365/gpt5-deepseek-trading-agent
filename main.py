import uuid

from graph import build_graph
from state import TradingState
from strategies.store import load_strategies
from apscheduler.schedulers.blocking import BlockingScheduler
import config


def run(ticker: str = config.TICKER):
    graph = build_graph(persist=True)
    run_config = {
        'configurable': {
            'thread_id': f'{ticker}-{uuid.uuid4()}',
            'checkpoint_ns': '',
        }
    }
    initial: TradingState = {
        'ticker':              ticker,
        'pdf_chunks':          [],
        'known_patterns':      [],
        'derived_strategies':  load_strategies(),  # carry over from last run
        'active_strategies':   [],
        'market_data':         {},
        'indicators':          {},
        'gpt_proposal':        None,
        'gpt_reasoning':       None,
        'gpt_strategies_used': [],
        'deepseek_proposal':   None,
        'deepseek_reasoning':  None,
        'deepseek_strategies_used': [],
        'consensus':           None,
        'consensus_reasoning': None,
        'retry_count':         0,
        'entry_price':         None,
        'exit_price':          None,
        'trade_executed':      False,
        'trade_pnl':           None,
        'revision_notes':      [],
        'trade_log':           [],
    }
    result = graph.invoke(initial, config=run_config)
    print(f'Decision : {result["consensus"]}')
    print(f'GPT      : {result["gpt_proposal"]} — {result["gpt_reasoning"]}')
    print(f'DeepSeek : {result["deepseek_proposal"]} — {result["deepseek_reasoning"]}')
    print(f'Notes    : {result["revision_notes"]}')
    return result


if __name__ == '__main__':
    # Run once immediately, then every weekday at 09:31 (market open + 1 min)
    run(config.TICKER)
    scheduler = BlockingScheduler(timezone='America/New_York')
    scheduler.add_job(run, 'cron', day_of_week='mon-fri',
                      hour=9, minute=31, args=[config.TICKER])
    scheduler.start()
