from state import TradingState


def consensus_node(state: TradingState) -> dict:
    gpt = state.get('gpt_proposal')
    ds  = state.get('deepseek_proposal')


    if gpt == ds:
        return {
            'consensus': gpt,
            'consensus_reasoning': f'Both analysts agreed: {gpt}. '
                                   f'GPT used {state.get("gpt_strategies_used")}. '
                                   f'DeepSeek used {state.get("deepseek_strategies_used")}.',
        }


    retries = state.get('retry_count', 0) + 1
    return {
        'consensus': None,
        'consensus_reasoning': f'Round {retries}: Disagreement — GPT={gpt}, DeepSeek={ds}.',
        'retry_count': retries,
    }


# ── Routing function (called by graph.add_conditional_edges) ───────
def route_consensus(state: TradingState) -> str:
    import config
    if state.get('consensus'):
        return 'execute'
    if state.get('retry_count', 0) >= config.MAX_RETRIES:
        state['consensus'] = 'HOLD'
        state['consensus_reasoning'] += ' Max retries — forced HOLD.'
        return 'execute'
    return 'retry_agents'
