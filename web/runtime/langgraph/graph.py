from types import SimpleNamespace

from langgraph import types

START, END = "__start__", "__end__"


class StateGraph:
    def __init__(self, schema=None):
        self.nodes, self.edges, self.branches, self.saved = {}, {}, {}, {}

    def add_node(self, name, function):
        self.nodes[name] = function

    def add_edge(self, source, target):
        self.edges[source] = target

    def add_conditional_edges(self, source, choose, targets):
        self.branches[source] = choose

    def compile(self, checkpointer=None):
        return self

    def get_state(self, config):
        return SimpleNamespace(values=self.saved[config["configurable"]["thread_id"]][0])

    def invoke(self, value, config):
        thread = config["configurable"]["thread_id"]
        types._answers.clear()
        if isinstance(value, types.Command):
            state, node = self.saved[thread]
            types._answers.append(value.resume)
        else:
            state, node = dict(value), self.edges[START]
        paused = {}
        while node != END:
            try:
                state = {**state, **self.nodes[node](state)}
            except types.Paused as pause:
                paused = {"__interrupt__": pause.args}
                break
            node = self.branches[node](state) if node in self.branches else self.edges[node]
        self.saved[thread] = (state, node)
        return {**state, **paused}
