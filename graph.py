import sqlite3

from langgraph.graph import StateGraph, END
from langgraph.checkpoint.sqlite import SqliteSaver
from state import TradingState
from nodes.pdf_node       import pdf_ingestion_node
from nodes.data_node      import market_data_node
from agents.gpt_agent     import gpt_agent_node
from agents.deepseek_agent import deepseek_agent_node
from nodes.consensus_node import consensus_node, route_consensus
from nodes.execution_node import execution_node
from nodes.revision_node  import revision_node


def build_graph(persist: bool = True):
    g = StateGraph(TradingState)


    g.add_node('ingest_pdfs',   pdf_ingestion_node)
    g.add_node('fetch_data',    market_data_node)
    g.add_node('gpt_agent',     gpt_agent_node)
    g.add_node('deepseek_agent',deepseek_agent_node)
    g.add_node('consensus',     consensus_node)
    g.add_node('execute',       execution_node)
    g.add_node('revise',        revision_node)


    g.set_entry_point('ingest_pdfs')
    g.add_edge('ingest_pdfs',    'fetch_data')
    g.add_edge('fetch_data',     'gpt_agent')
    g.add_edge('gpt_agent',      'deepseek_agent')
    g.add_edge('deepseek_agent', 'consensus')


    g.add_conditional_edges('consensus', route_consensus, {
        'execute':      'execute',
        'retry_agents': 'gpt_agent',
    })


    g.add_edge('execute', 'revise')
    g.add_edge('revise',  END)


    if persist:
        conn = sqlite3.connect('checkpoints.db', check_same_thread=False)
        memory = SqliteSaver(conn)
        return g.compile(checkpointer=memory)
    return g.compile()
