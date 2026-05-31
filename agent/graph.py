from langgraph.graph import StateGraph, START, END
from agent.state import ClipState
from agent.downloader import downloader_node
from agent.transcriber import transcriber_node
from agent.analyzer import analyzer_node
from agent.clipper import clipper_node
from agent.finalizer import finalizer_node


def build_graph():
    g = StateGraph(ClipState)
    g.add_node("downloader",   downloader_node)
    g.add_node("transcriber",  transcriber_node)
    g.add_node("analyzer",     analyzer_node)
    g.add_node("clipper",      clipper_node)
    g.add_node("finalizer",    finalizer_node)

    g.add_edge(START,        "downloader")
    g.add_edge("downloader", "transcriber")
    g.add_edge("transcriber","analyzer")
    g.add_edge("analyzer",   "clipper")
    g.add_edge("clipper",    "finalizer")
    g.add_edge("finalizer",  END)

    return g.compile()
