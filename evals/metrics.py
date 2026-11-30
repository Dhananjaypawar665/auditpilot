
def calculate_metrics(
    predicted_ids,
    actual_ids
) -> dict:

    predicted = set(predicted_ids)

    actual = set(actual_ids)

    tp = len(predicted & actual)

    fp = len(predicted - actual)

    fn = len(actual - predicted)

    precision = (
        tp / (tp + fp)
        if tp + fp else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn else 0.0
    )

    f1 = (
        2 * precision * recall
        / (precision + recall)
        if precision + recall else 0.0
    )

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1_score": round(f1, 4)
    }
