from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from agents.prompts import SYSTEM_PROMPT, build_agent_prompt
from state import TradingState
import config, json


llm_gpt = ChatOpenAI(
    model='gpt-5',   # replace with 'gpt-5' when available
    api_key=config.OPENAI_API_KEY,
    temperature=0.15,
    response_format={'type': 'json_object'},
)


def gpt_agent_node(state: TradingState) -> dict:
    response = llm_gpt.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=build_agent_prompt(state)),
    ])
    try:
        p = json.loads(response.content)
        return {
            'gpt_proposal':        p.get('decision', 'HOLD'),
            'gpt_reasoning':       p.get('reasoning', ''),
            'gpt_strategies_used': p.get('strategies_used', []),
        }
    except Exception as e:
        return {'gpt_proposal': 'HOLD', 'gpt_reasoning': f'Parse error: {e}', 'gpt_strategies_used': []}
