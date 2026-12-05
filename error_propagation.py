
# from error_detection import judge_agent
# def propagate_errors(state):
#     """
#     Propagates errors from one agent to the next in the MAS.

#     Args:
#         state (MASState): The current state of the MAS.
#     """


#     agent_order = ["planner", "research", "analyst", "decision"]
#     check_error_result = check_error(state)

#     for agent in agent_order:
#         if check_error_result[agent]["is_error"]:
#             state["errors"].append({
#                 "agent": agent.capitalize(),
#                 "error_type": check_error_result[agent]["error_type"],
#                 "description": check_error_result[agent]["explanation"]
#             })

#     #Check for errors in the current state and propagate them to the next agent
#     print("Current State Errors:", state)
#     propagation_length = 0
#     error_origin = None
#     affected_agents = []

#     if "errors" in state and state['errors']:
#         origin_agent = state['errors'][0]['agent']
        
#         remaining_agents = state['errors'][1:]
#         for i in range(len(remaining_agents)):
#             affected_agents.append(remaining_agents[i]['agent'])

#         propagation_length = len(affected_agents)


    
#     output = {
#         "propagation_length": propagation_length,
#         "error_origin": origin_agent,
#         "affected_agents": affected_agents,
#         "root_cause": origin_agent
#     }
#     return output, state


# def check_error(state):
#     agent_order = ["planner", "research", "analyst", "decision"]
#     query = state.get("user_query", "")
#     planner = state.get("planner_output", "")
#     research = state.get("research_output", "")
#     analyst = state.get("analyst_output", "")
#     decision = state.get("decision_output", "")
#     result = {}
#     for agent in agent_order:
#         judgement = judge_agent(query,state.get(f'{agent}_context'),state.get(f'{agent}_output'))
#         print(f'-------------------{agent} agent judgement ----------------------')
#         print(judgement)
#         print('\n')
    
#         result[agent] = judgement
#     return result


import networkx as nx

from error_detection import judge_agent


def check_error(state):
    agent_order = [
        "planner", "research", "analyst", "decision"
    ]

    query = state.get("user_query", "")
    results = {}

    for agent in agent_order:
        judgement = judge_agent(
            query,
            state.get(f"{agent}_context", ""),
            state.get(f"{agent}_output", ""),
        )

        results[agent] = judgement

        print(
            f"[GEP-MAS] {agent.upper()}: "
            f"{'ERROR' if judgement['is_error'] else 'NORMAL'}"
        )

    return results


def propagate_errors(state, graph):
    """
    Detect errors, inspect graph dependencies, and identify
    candidate origins and downstream erroneous agents.

    graph: NetworkX DiGraph with lowercase agent names.
    """

    # 1. Obtain independent predictions for this run
    judgements = check_error(state)

    # 2. Rebuild error records; do not reuse stale errors
    state["errors"] = []

    for agent, judgement in judgements.items():
        if judgement["is_error"]:
            state["errors"].append({
                "agent": agent,
                "error_type": judgement.get(
                    "error_type", "unknown"
                ),
                "description": judgement.get(
                    "explanation", ""
                ),
            })

    erroneous = {
        agent
        for agent, judgement in judgements.items()
        if judgement["is_error"] and graph.has_node(agent)
    }

    # 3. Handle the no-error case
    if not erroneous:
        return {
            "error_origin": None,
            "root_cause_candidates": [],
            "affected_agents": [],
            "propagation_path": [],
            "propagation_length": 0,
            "judgements": judgements,
        }

    # 4. Find erroneous nodes without an erroneous
    #    upstream ancestor in the interaction graph
    candidates = []

    for agent in erroneous:
        erroneous_ancestors = (
            nx.ancestors(graph, agent) & erroneous
        )

        if not erroneous_ancestors:
            candidates.append(agent)

    # 5. Trace downstream erroneous nodes
    #    This establishes reachability, not causation.
    affected_by_root = {}

    for root in candidates:
        descendants = nx.descendants(graph, root)

        affected = [
            node for node in graph.nodes
            if node in descendants
            and node in erroneous
        ]

        affected_by_root[root] = affected

    # 6. Use a single origin only when unambiguous
    if len(candidates) == 1:
        root = candidates[0]
        affected = affected_by_root[root]

        # Shortest graph path through erroneous nodes
        path_graph = graph.subgraph(erroneous | {root})

        # Include normal intermediary nodes only if the
        # evidence shows they belong to the dependency path.
        paths = {}

        for node in affected:
            try:
                paths[node] = nx.shortest_path(
                    graph, source=root, target=node
                )
            except nx.NetworkXNoPath:
                continue

        # Report the path to the furthest affected agent.
        propagation_path = (
            max(paths.values(), key=len)
            if paths else [root]
        )

        propagation_length = len(propagation_path) - 1

    else:
        root = None
        affected = []
        propagation_path = []
        propagation_length = 0

    return {
        "error_origin": root,
        "root_cause_candidates": candidates,
        "affected_agents": affected,
        "propagation_path": propagation_path,
        "propagation_length": propagation_length,
        "judgements": judgements,
    }
