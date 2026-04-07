from state import TradingState
from datetime import datetime, timezone


PORTFOLIO_VALUE = 10_000   # replace with live account balance query
RISK_PCT        = 0.02     # risk 2% of portfolio per trade


def execution_node(state: TradingState) -> dict:
    decision = state['consensus']
    price    = state['indicators']['close']
    atr      = state['indicators'].get('atr_14', price * 0.01)


    # Position sizing: shares = (portfolio * risk%) / (1.5 * ATR)
    stop_dist = 1.5 * atr
    shares    = int((PORTFOLIO_VALUE * RISK_PCT) / stop_dist)


    log = {
        'timestamp':  datetime.now(timezone.utc).isoformat(),
        'ticker':     state['ticker'],
        'decision':   decision,
        'price':      price,
        'shares':     shares,
        'stop_dist':  round(stop_dist, 2),
        'gpt':        state.get('gpt_proposal'),
        'deepseek':   state.get('deepseek_proposal'),
        'strategies': list(set(
                          state.get('gpt_strategies_used', []) +
                          state.get('deepseek_strategies_used', [])
                      )),
        'reasoning':  state.get('consensus_reasoning'),
        'retries':    state.get('retry_count', 0),
    }


    # ── Broker call (replace with live API) ──────────────────────
    if decision in ('BUY', 'SELL') and shares > 0:
        print(f'[ORDER] {decision} {shares} shares of {state["ticker"]} @ {price}')
        # Example Alpaca call:
        # api.submit_order(symbol=state['ticker'], qty=shares,
        #                  side=decision.lower(), type='market',
        #                  time_in_force='day')


    return {
        'trade_executed': True,
        'entry_price':    price,
        'trade_log':      state.get('trade_log', []) + [log],
    }
