from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from strategies.store import load_strategies, add_or_update
from state import TradingState
import config, json

llm_rev = ChatOpenAI(model='gpt-5', api_key=config.OPENAI_API_KEY, temperature=0.1,
                     response_format={'type': 'json_object'})


REVISION_SYSTEM = '''
You are a trading strategy optimizer.
You receive: the strategies used in a trade, the decision made, and the resulting P&L.
Your job is to revise the strategy rules to improve future performance.
Return JSON: {
  'revised_strategies': [
    {'name': str, 'rules': str, 'confidence': float, 'change_reason': str}
  ],
  'general_notes': str
}
'''


def revision_node(state: TradingState) -> dict:
    last_trade = state.get('trade_log', [{}])[-1]
    pnl        = state.get('trade_pnl', 0.0)   # filled by broker callback
    current    = load_strategies()


    prompt = f'''
Trade summary: {json.dumps(last_trade, indent=2)}
Realised P&L: {pnl}
Current strategies in store: {json.dumps(current, indent=2)}
Revise the strategies that contributed to this trade.
If profitable: increase confidence and refine the entry/exit rules.
If losing:     lower confidence, identify the market condition that caused
               the failure, and add a filter rule to avoid it next time.
'''


    resp     = llm_rev.invoke([SystemMessage(content=REVISION_SYSTEM),
                               HumanMessage(content=prompt)])
    result   = json.loads(resp.content)
    notes    = [result.get('general_notes', '')]


    for s in result.get('revised_strategies', []):
        add_or_update(s['name'], s['rules'], s['confidence'], 'revision_node')


    updated = load_strategies()
    return {'derived_strategies': updated, 'revision_notes': notes}
