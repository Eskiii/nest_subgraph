from typing import TypedDict
from langgraph.graph import StateGraph,  START, MessagesState, END
from langgraph.pregel.remote import RemoteGraph
from langgraph_sdk import get_client, get_sync_client
from langgraph.types import interrupt, Command


# builder = StateGraph(State, input=InputState, config_schema=Configuration)
class State(MessagesState):
    some_text: str = "default text"
    
builder = StateGraph(State)

def dummy_node(state):
    print(f"Dummy node called with state: {state}")
    return {
        "messages": [{"role": "assistant", "content": "This is a dummy response."}],
        "some_text": "This is a dummy response."
        }

def sub_graph_node1(state):
    value = interrupt(  
        {
            "text_to_revise": state["some_text"]  
        }
    )
    return {
        "messages": [{"role": "assistant", "content": "This is a sub dummy response."}],
        "some_text": value
        }

def sub_graph_node2(state):
    value = interrupt(  
        {
            "text_to_revise": state["some_text"]  
        }
    )
    return {
        "messages": [{"role": "assistant", "content": "This is a sub dummy response 2."}],
        "some_text": value
        }

def build_sub_graph():
    sub_builder = StateGraph(State)
    sub_builder.add_node("child1", sub_graph_node1)
    sub_builder.add_node("child2", sub_graph_node2)
    sub_builder.add_edge("child1", "child2")
    sub_builder.add_edge(START, "child1")
    sub_builder.add_edge("child2", END)
    return sub_builder.compile(name="sub_graph")


sub_graph = build_sub_graph()
builder.add_node("sub_graph", sub_graph)
builder.add_node("dummy", dummy_node)
builder.add_edge(START, "dummy")
builder.add_edge("dummy", "sub_graph")
builder.add_edge("sub_graph", END)
graph = builder.compile(name="use_sub_graph")


if __name__ == "__main__":
    for chunk in graph.stream({
    "messages": [{"role": "user", "content": "你好"}]
    }, stream_mode=["checkpoints", "values"], subgraphs=True):
        print(chunk)
