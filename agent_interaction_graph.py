import networkx as nx

from error_propagation import propagate_errors
def build_gep_graph(result):
    """
    Build an evidence-tracing graph from the MAS execution history.

    Nodes represent agents.
    Edges represent information passed between agents.
    """
    #error_propagation_result,result = propagate_errors(result)
    graph = nx.DiGraph()

    messages = result.get("messages", [])
    errors = result.get("errors", [])
    graph.add_node("__start__", step=-1, output="", error=None)
    for index, message in enumerate(messages):
        agent = message["agent"].lower()
        error = fetch_error(agent, errors)  # Fetch the error for the agent if it exists

        graph.add_node(
            agent,
            output=message.get("output", ""),
            step=index,
            error=error
        )
    graph.add_node("__end__", step=len(messages), output="", error=None)
    for index in range(len(messages) - 1):
        source = messages[index]
        target = messages[index + 1]
        if index == 0: 
            graph.add_edge(
                "__start__",
                source["agent"].lower(),
                message_id=f"msg_{index}",
                error= None,  # No error for the start node
                source_output="",   
                target_input=""
            )

        graph.add_edge(
            source["agent"].lower(),
            target["agent"].lower(),
            message_id=f"msg_{index + 1}",
            error=fetch_error(source["agent"].lower(), errors),  # Fetch the error for the source agent if it exists
            source_output=source.get("output", ""),
            target_input=target.get("output", ""),
        )

        if index == len(messages) - 2:  # Last edge to the end node
            graph.add_edge(
                target["agent"].lower(),
                "__end__",
                message_id=f"msg_{index + 2}",
                error=fetch_error(target["agent"].lower(), errors),  # Fetch the error for the target agent if it exists
                source_output=target.get("output", ""),
                target_input="",  # No input for the end node
            )

    print("\n" + "=" * 70)
    print("GEP-MAS INTERACTION GRAPH")
    print("=" * 70)

    print("Agents:")
    for node, attributes in graph.nodes(data=True):
        print(f"  {node}: step={attributes['step']}")

    print("\nInformation-flow edges:")
    for source, target, attributes in graph.edges(data=True):
        print(
            f"  {source} -> {target} "
            f"| Message ID: {attributes['message_id']}"
            f" | Error: {attributes['error']}"
        )

    return graph


def fetch_error(agent,errors):
    """
    Fetch the error associated with a specific agent from the errors list.

    Args:
        agent (str): The name of the agent.
        errors (list): A list of error dictionaries.

    Returns:
        str or None: The error message if found, otherwise None.
    """
    for error in errors:
        if error["agent"].lower() == agent.lower():
            return error
    return None