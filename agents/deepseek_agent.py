from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from agents.prompts import SYSTEM_PROMPT, build_agent_prompt
from state import TradingState
import config, json


llm_ds = ChatOpenAI(
    model='deepseek-reasoner',
    api_key=config.DEEPSEEK_API_KEY,
    base_url=config.DEEPSEEK_BASE_URL,
    temperature=0.15,
)


def deepseek_agent_node(state: TradingState) -> dict:
    gpt_context = {
        'decision':   state.get('gpt_proposal'),
        'reasoning': state.get('gpt_reasoning'),
        'confidence': 0.0,
    }
    response = llm_ds.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=build_agent_prompt(state, other_proposal=gpt_context)),
    ])
    raw = response.content
    # DeepSeek may wrap JSON in markdown fences — strip them
    if '```' in raw:
        raw = raw.split('```')[1].lstrip('json').strip()
    try:
        p = json.loads(raw)
        return {
            'deepseek_proposal': p.get('decision', 'HOLD'),
            'deepseek_reasoning': p.get('reasoning', ''),
            'deepseek_strategies_used': p.get('strategies_used', []),
        }
    except Exception as e:
        return {'deepseek_proposal': 'HOLD', 'deepseek_reasoning': f'Parse error: {e}', 'deepseek_strategies_used': []}
