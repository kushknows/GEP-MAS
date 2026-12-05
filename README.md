# GEP-MAS
TEGT stands for Transparent Evidence-Based Graph Traversal.
GEP-MAS is a prototype for exploring error detection and error propagation in a
multi-agent system. A LangGraph workflow passes a user query through four
sequential agents:

1. **Planner** breaks the task into steps.
2. **Research** responds to the plan.
3. **Analyst** examines the research output.
4. **Decision** produces a final response.

The project can optionally inject an error into one agent's response, asks a
separate LLM judge to assess each agent's output, summarizes the detected error
propagation, and calculates detection and propagation metrics.

## Architecture

### Runtime flow

```text
User query
    |
    v
Planner -> Research -> Analyst -> Decision
                |         |          |
                +---------+----------+
                          |
                          v
                 Error detection judge
                          |
                          v
             Error propagation summary
                          |
                          v
              Evaluation and terminal output
```

The application is organized as a sequential LangGraph state machine. Each
agent receives the shared workflow state, uses the previous agent's output
where applicable, and adds its context, response, and message to that state.
Agent prompts are sent to OpenRouter through `llm.py`. If error injection is
enabled, `error_injection.py` can alter the selected agent's response before it
is saved to the state.

After the workflow completes, `error_propagation.py` calls the judge from
`error_detection.py` for each agent. The judgments are used to identify the
first detected error and subsequent affected agents. `evaluation.py` compares
these predictions with the ground-truth values configured in `main.py` and
prints detection and propagation metrics. The workflow and propagation result
are also displayed in the terminal.

Langfuse tracing is configured in `main.py` and attached as a LangGraph
callback. The optional `agent_interaction_graph.py` module is intended to
construct a directed graph from agent-to-agent messages.

### Module responsibilities

```text
main.py
├── Builds and runs the LangGraph workflow
├── Configures Langfuse tracing
├── Calls error propagation and evaluation
└── Prints results and the workflow trace

llm.py                     OpenRouter model client
error_injection.py         Optional response error injection
error_detection.py         LLM-based output judge
error_propagation.py       Per-agent judgments and propagation summary
evaluation.py              Detection and propagation metrics/report
agent_interaction_graph.py Directed graph of agent interactions
graph_propagation_viz.py   Terminal workflow/propagation visualization
```

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- An [OpenRouter](https://openrouter.ai/) API key
- A Langfuse account and credentials if you want tracing

## Setup

Clone the repository and change into its directory, then install the locked
project dependencies:

```powershell
uv sync
```

Create a `.env` file in the project root:

```dotenv
OPENROUTER_API_KEY=your-openrouter-api-key

# Optional: enable Langfuse tracing
LANGFUSE_PUBLIC_KEY=your-langfuse-public-key
LANGFUSE_SECRET_KEY=your-langfuse-secret-key
LANGFUSE_BASE_URL=https://cloud.langfuse.com
```

Do not commit `.env` or publish API keys. The application uses OpenRouter for
agent responses and error judgments. Calls to these models may incur usage
charges.

## Run

Run the example workflow from the project root:

```powershell
uv run python main.py
```

The example query is currently defined in `main.py`. The program prints agent
outputs, error judgments and propagation information, evaluation metrics, and
a terminal visualization of the workflow.

> **Current limitation:** The interaction graph helper expects each message to
> contain `sender`, `receiver`, `message_id`, and `message`. The workflow in
> `main.py` currently records messages using `agent` and `output` instead, so
> the interaction-graph stage can raise a `KeyError`. Also, error propagation
> currently assumes at least one error has been detected. The run may therefore
> stop before printing all output unless those paths are addressed.

## Optional error injection

Error injection is disabled unless `ERROR_INJECTION_ENABLED` is exactly
`True`. To enable it, set the following variables in `.env`:

```dotenv
ERROR_INJECTION_ENABLED=True
ERROR_ENJECTION_AGENT=research
ERROR_ENJECTION_VALUE=Use Student score = 62
```

`ERROR_ENJECTION_AGENT` must match one of the agent names in lowercase:
`planner`, `research`, `analyst`, or `decision`. The `ENJECTION` spelling is
used by the current implementation.

## Evaluation metrics

`evaluation.py` provides `evaluate_gep_mas` and `display_metrics`. The metrics
cover:

- **Error detection:** accuracy, precision, recall, and F1 score
- **Root-cause identification:** whether the predicted origin matches the
  expected origin
- **Affected-agent identification:** precision, recall, and F1 score
- **Propagation path:** exact match between expected and predicted paths

The evaluation inputs in `main.py` are currently fixed to an example where the
Research Agent is the error origin and the Analyst and Decision Agents are
affected. Update the `true_labels`, `true_root`, `true_affected`, and
`true_path` values in `evaluate_run` to match the ground truth for another
experiment.

## Project files

| File | Purpose |
| --- | --- |
| `main.py` | Defines and runs the LangGraph workflow and prints evaluation results. |
| `llm.py` | Creates OpenRouter chat-completion requests. |
| `error_injection.py` | Optionally modifies an agent's response to inject an error. |
| `error_detection.py` | Uses an LLM judge to classify agent outputs. |
| `error_propagation.py` | Collects error judgments and builds a propagation summary. |
| `evaluation.py` | Computes and displays detection and propagation metrics. |
| `agent_interaction_graph.py` | Builds and prints a directed agent interaction graph. |
| `graph_propagation_viz.py` | Prints the workflow and error trace in the terminal. |

## License

This project is distributed under the Apache License 2.0. See [LICENSE](LICENSE)
for details.
