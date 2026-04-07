from pdf_loader.loader  import load_all_pdfs
from pdf_loader.chunker import chunk_text
from state import TradingState


def pdf_ingestion_node(state: TradingState) -> dict:
    pages  = load_all_pdfs('strategy_pdfs')
    chunks = chunk_text(pages)
    return {'pdf_chunks': chunks}
