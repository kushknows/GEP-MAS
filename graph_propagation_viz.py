
# import os
# from networkx import Graph



# def draw_graph(graph, error_propagation_result=None):
#     """
#     Draws the graph using ASCII art.
#     Graph(nodes={'__start__': Node(id='__start__', name='__start__', data=RunnableCallable(tags=None, recurse=True, explode_args=False, func_accepts={}), metadata=None), 'planner': Node(id='planner', name='planner', data=planner(tags=None, recurse=True, explode_args=False, func_accepts={}), metadata=None), 'research': Node(id='research', name='research', data=research(tags=None, recurse=True, explode_args=False, func_accepts={}), metadata=None), 'analyst': Node(id='analyst', name='analyst', data=analyst(tags=None, recurse=True, explode_args=False, func_accepts={}), metadata=None), 'decision': Node(id='decision', name='decision', data=decision(tags=None, recurse=True, explode_args=False, func_accepts={}), metadata=None), '__end__': Node(id='__end__', name='__end__', data=None, metadata=None)}, edges=[Edge(source='__start__', target='planner', data=None, conditional=False), Edge(source='analyst', target='decision', data=None, conditional=False), Edge(source='planner', target='research', data=None, conditional=False), Edge(source='research', target='analyst', data=None, conditional=False), Edge(source='decision', target='__end__', data=None, conditional=False)])


#     """


#     error_origin_node = error_propagation_result.get('error_origin')
#     affected_nodes = []
#     for node in error_propagation_result.get('affected_agents', []):
#         affected_nodes.append(node.lower())

       
#     nodes = graph.get_graph().nodes
#     edges = graph.get_graph().edges




    


#     for node in nodes:

#         source = node

#         target = get_targets(graph, source)

#         # Set Edge Data based on Error Propagation
        

#         if source == error_origin_node.lower():
#             #print(source)
#             print(f" │                   Error Origin Agent with Error {os.getenv("ERROR_ENJECTION_VALUE","")}")
#             print(" ▼")
#             print(target)
        
#         if source in affected_nodes:
#             #print(source)
#             print(f"│                   Affected Agent with Error {os.getenv("ERROR_ENJECTION_VALUE","")}")
#             print(" ▼") 
#             print(target)

#             #raph.get_graph().edges[edge.source, edge.target].data= f'Affected Agent with Error {os.env.get("ERROR_ENJECTION_VALUE","")}'
#         if source ==  "__start__":
#             print(source)
#             print(" │")
#             print(" ▼")
#             print(target)
        
#         if source != error_origin_node.lower() and source not in affected_nodes and source != "__start__":
#             #print(source)
#             print(" │")
#             print(" ▼")
#             print(target)
        

#         if target == "__end__":

#             break



# def get_targets(graph, source):
#     """

#     """
#     for edge in graph.get_graph().edges:
#         if edge.source == source:
#             target =  edge.target
#             return target
#         else:
#             target = None
#     return target



import os


# ANSI terminal colors
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BLUE = "\033[94m"
CYAN = "\033[96m"
GRAY = "\033[90m"


def draw_graph(user_query, graph, error_propagation_result=None):
    """Display the LangGraph workflow and error propagation trace."""

    result = error_propagation_result or {}

    error_origin = result.get("error_origin")
    error_origin = error_origin.lower() if error_origin else None

    affected_agents = {
        agent.lower()
        for agent in result.get("affected_agents", [])
        if isinstance(agent, str)
    }

    # Support both the existing environment variable name
    # and the corrected spelling.
    error_value = (
        os.getenv("ERROR_INJECTION_VALUE")
        or os.getenv("ERROR_ENJECTION_VALUE", "Unknown error")
    )

    # Extract nodes and edges from the LangGraph
    graph_data = graph.get_graph()
    edges = list(graph_data.edges)

    # Build a source-to-target lookup
    targets = {}
    for edge in edges:
        targets.setdefault(edge.source, []).append(edge.target)

    print("\n" + CYAN + BOLD + "=" * 58 + RESET)
    print(CYAN + BOLD + "          GEP-MAS ERROR PROPAGATION TRACE" + RESET)
    print(CYAN + BOLD + "=" * 58 + RESET)
    #Print User Query
    print(f"{BOLD}User Query     :{RESET} {user_query}")
    
    print(f"{BOLD}Injected Error :{RESET} {error_value}")
    print(f"{BOLD}Error Origin   :{RESET} {error_origin or 'Not identified'}")
    print(
        f"{BOLD}Affected Agents:{RESET} "
        f"{', '.join(sorted(affected_agents)) or 'None identified'}"
    )

    print(GRAY + "-" * 58 + RESET)
    print(f"{BLUE}Legend:{RESET} "
          f"{GREEN}Normal{RESET} | "
          f"{RED}Error Origin{RESET} | "
          f"{YELLOW}Affected{RESET}")

    # Follow the main workflow from START
    current = "__start__"
    visited = set()
    trace = []

    while current not in visited:
        visited.add(current)

        next_nodes = targets.get(current, [])
        if not next_nodes:
            break

        # This trace assumes a single sequential path.
        next_node = next_nodes[0]

        if current == "__start__":
            print(f"\n{CYAN}{BOLD}  ● START{RESET}")
        else:
            color = GREEN
            status = "NORMAL"

            if current.lower() == error_origin:
                color = RED
                status = "ERROR ORIGIN"
            elif current.lower() in affected_agents:
                color = YELLOW
                status = "AFFECTED"

            label = current.replace("_", " ").upper()

            print(f"\n{color}  ┌{'─' * 38}┐{RESET}")
            print(f"{color}  │ {label:<36} │{RESET}")
            print(f"{color}  │ STATUS: {status:<28} │{RESET}")
            print(f"{color}  └{'─' * 38}┘{RESET}")

            trace.append(current)

            if (
                current.lower() == error_origin
                or current.lower() in affected_agents
            ):
                print(f"  {RED}⚠ Error propagation detected{RESET}")

        print(f"  {GRAY}│{RESET}")
        print(f"  {BLUE}▼{RESET}")

        if next_node == "__end__":
            print(f"{CYAN}{BOLD}  ● END{RESET}")
            break

        current = next_node

    print("\n" + CYAN + BOLD + "=" * 58 + RESET)
    print(f"{BOLD}ROOT CAUSE:{RESET} "
          f"{RED}{error_origin or 'Not identified'}{RESET}")
    print(f"{BOLD}AFFECTED AGENT COUNT:{RESET} "
          f"{YELLOW}{len(affected_agents)}{RESET}")
    print(f"{GREEN}{BOLD}✓ Trace completed{RESET}")
    print(CYAN + "=" * 58 + RESET + "\n")


def get_targets(graph, source):
    """Return all outgoing target nodes for a source node."""
    return [
        edge.target
        for edge in graph.get_graph().edges
        if edge.source == source
    ]
