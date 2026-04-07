import json
from pdf_loader.chunker import semantic_search

SYSTEM_PROMPT = '''
You are an expert quantitative trading analyst and strategy researcher.


You have been given excerpts from research PDFs and trading manuals.
Your primary job is to:
  1. Read the PDF excerpts carefully.
  2. Identify named trading strategies, market patterns, and rules described.
  3. Map those strategies to the current market data and indicators provided.
  4. Select the strategies most applicable to current conditions.
  5. Produce a trading decision grounded ONLY in what the PDFs describe.


Do not invent rules not found in the PDFs.
Do not use general knowledge unless it matches something in the PDFs.
Cite which strategy from the PDFs led to your decision.


Respond ONLY with valid JSON — no markdown, no extra text:
{
  "decision": "BUY" | "SELL" | "HOLD",
  "strategies_used": ["<strategy name from PDF>", ...],
  "reasoning": "<concise justification citing PDF source>",
  "confidence": 0.0-1.0,
  "suggested_stop_loss": <price or null>,
  "suggested_take_profit": <price or null>
}
'''

def build_agent_prompt(state, other_proposal=None) -> str:
    # Pull top-8 most relevant PDF chunks for current market context
    query   = f"{state['ticker']} trading signal strategy {state['indicators']}"
    context = semantic_search(query, state['pdf_chunks'])


    # Append active revised strategies from the store
    derived = state.get('derived_strategies', [])
    derived_text = json.dumps(derived, indent=2) if derived else 'None yet.'


    prompt  = f'TICKER: {state["ticker"]}\n'
    prompt += f'CURRENT CLOSE: {state["indicators"]["close"]}\n'
    prompt += f'INDICATORS:\n{json.dumps(state["indicators"], indent=2)}\n\n'

    prompt += f'PDF KNOWLEDGE BASE (most relevant excerpts):\n'
    for i, chunk in enumerate(context, 1):
        prompt += f'  [{i}] {chunk[:300]}\n'
    prompt += f'\nPREVIOUSLY DERIVED STRATEGIES (from prior runs):\n{derived_text}\n'

    if other_proposal:
        prompt += f'\nOTHER ANALYST PROPOSED: {other_proposal["decision"]} '
        prompt += f'(confidence {other_proposal["confidence"]}) because: '
        prompt += f'{other_proposal["reasoning"]}\n'
        prompt += 'You may agree or disagree — provide your own independent analysis.\n'

    prompt += '\nWhat is your trading decision?'
    return prompt
