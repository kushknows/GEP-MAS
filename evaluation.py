
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)


# Terminal colors
RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[96m"
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
GRAY = "\033[90m"


def print_header(title):
    print(f"\n{CYAN}{BOLD}{'═' * 62}{RESET}")
    print(f"{CYAN}{BOLD}{title.center(62)}{RESET}")
    print(f"{CYAN}{BOLD}{'═' * 62}{RESET}")


def print_metric(label, value, percentage=True):
    if value is None:
        formatted = "N/A"
        color = GRAY
    elif isinstance(value, bool):
        formatted = "PASS" if value else "FAIL"
        color = GREEN if value else RED
    elif percentage:
        formatted = f"{value * 100:6.2f}%"
        color = GREEN if value >= 0.80 else YELLOW
    else:
        formatted = str(value)
        color = CYAN

    print(
        f"  {label:<36}"
        f"{color}{BOLD}{formatted:>12}{RESET}"
    )


def evaluate_gep_mas(
    true_labels,
    predicted_labels,
    true_root,
    predicted_root,
    true_affected,
    predicted_affected,
    true_path,
    predicted_path,
):
    """Evaluate GEP-MAS error detection and propagation tracing."""

    # 1. Error detection
    detection = {
        "accuracy": accuracy_score(
            true_labels, predicted_labels
        ),
        "precision": precision_score(
            true_labels, predicted_labels,
            zero_division=0,
        ),
        "recall": recall_score(
            true_labels, predicted_labels,
            zero_division=0,
        ),
        "f1_score": f1_score(
            true_labels, predicted_labels,
            zero_division=0,
        ),
    }

    # 2. Root-cause identification
    root_correct = (
        true_root.lower() == predicted_root.lower()
        if true_root is not None and predicted_root is not None
        else None
    )

    # 3. Affected-agent identification
    true_set = {x.lower() for x in true_affected}
    predicted_set = {x.lower() for x in predicted_affected}

    tp = len(true_set & predicted_set)
    fp = len(predicted_set - true_set)
    fn = len(true_set - predicted_set)

    affected_precision = tp / (tp + fp) if tp + fp else 0
    affected_recall = tp / (tp + fn) if tp + fn else 0

    affected_f1 = (
        2 * affected_precision * affected_recall
        / (affected_precision + affected_recall)
        if affected_precision + affected_recall
        else 0
    )

    # 4. Propagation-path matching
    path_correct = (
        [x.lower() for x in true_path]
        == [x.lower() for x in predicted_path]
        if true_path is not None and predicted_path is not None
        else None
    )

    return {
        **detection,
        "root_cause_correct": root_correct,
        "affected_precision": affected_precision,
        "affected_recall": affected_recall,
        "affected_f1": affected_f1,
        "path_exact_match": path_correct,
    }


def display_metrics(results):
    """Display evaluation metrics as a formatted report."""

    print_header("GEP-MAS PERFORMANCE EVALUATION")

    print(f"\n{BLUE}{BOLD} [1] ERROR DETECTION METRICS{RESET}")
    print(f"  {GRAY}{'-' * 48}{RESET}")

    for key, label in [
        ("accuracy", "Detection Accuracy"),
        ("precision", "Detection Precision"),
        ("recall", "Detection Recall"),
        ("f1_score", "Detection F1-Score"),
    ]:
        print_metric(label, results[key])

    print(f"\n{BLUE}{BOLD} [2] ROOT-CAUSE ANALYSIS{RESET}")
    print(f"  {GRAY}{'-' * 48}{RESET}")

    print_metric(
        "Root Cause Identified Correctly",
        results["root_cause_correct"],
        percentage=False,
    )

    print(f"\n{BLUE}{BOLD} [3] AFFECTED-AGENT DETECTION{RESET}")
    print(f"  {GRAY}{'-' * 48}{RESET}")

    for key, label in [
        ("affected_precision", "Affected-Agent Precision"),
        ("affected_recall", "Affected-Agent Recall"),
        ("affected_f1", "Affected-Agent F1-Score"),
    ]:
        print_metric(label, results[key])

    print(f"\n{BLUE}{BOLD} [4] PROPAGATION TRACE ANALYSIS{RESET}")
    print(f"  {GRAY}{'-' * 48}{RESET}")

    print_metric(
        "Propagation Path Exact Match",
        results["path_exact_match"],
        percentage=False,
    )

    print(f"\n{CYAN}{BOLD}{'═' * 62}{RESET}")
    print(
        f"{GREEN}{BOLD}"
        "  ✓ PERFORMANCE EVALUATION COMPLETED"
        f"{RESET}"
    )
    print(f"{CYAN}{BOLD}{'═' * 62}{RESET}\n")


# if __name__ == "__main__":

#     # Illustrative experiment:
#     # Hallucination originates from Research Agent.

#     results = evaluate_gep_mas(
#         true_labels=[0, 0, 1, 1, 1],
#         predicted_labels=[0, 0, 1, 1, 0],
#         true_root="research",
#         predicted_root="research",
#         true_affected=["analyst", "decision"],
#         predicted_affected=["analyst", "decision"],
#         true_path=["research", "analyst", "decision"],
#         predicted_path=["research", "analyst", "decision"],
#     )

#     display_results(results)
