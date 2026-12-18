from collections import Counter


LABELS = ("PER", "ORG", "LOC")


def calculate_scores(tp, fp, fn):
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    return {
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "support": tp + fn,
    }


def entity_key(entity):
    return (
        entity["start"],
        entity["end"],
        entity["label"],
    )


class NEREvaluator:
    def __init__(self):
        self.tp = Counter()
        self.fp = Counter()
        self.fn = Counter()

    def update(self, gold, predicted, rejected=None):
        gold_set = {entity_key(e) for e in gold}
        predicted_set = {entity_key(e) for e in predicted}

        true_positives = gold_set & predicted_set
        false_positives = predicted_set - gold_set
        false_negatives = gold_set - predicted_set

        for _, _, label in true_positives:
            self.tp[label] += 1

        for _, _, label in false_positives:
            self.fp[label] += 1

        for _, _, label in false_negatives:
            self.fn[label] += 1

        rejected = rejected or []

        for entity in rejected:
            self.fp[entity["label"]] += 1

        return {
            "tp": len(true_positives),
            "fp": len(false_positives) + len(rejected),
            "fn": len(false_negatives),
        }

    def compute(self):
        per_class = {
            label: calculate_scores(
                self.tp[label],
                self.fp[label],
                self.fn[label],
            )
            for label in LABELS
        }

        micro = calculate_scores(
            sum(self.tp.values()),
            sum(self.fp.values()),
            sum(self.fn.values()),
        )

        macro = {
            metric: round(
                sum(
                    per_class[label][metric]
                    for label in LABELS
                ) / len(LABELS),
                6,
            )
            for metric in ("precision", "recall", "f1")
        }

        return {
            "micro": micro,
            "macro": macro,
            "per_class": per_class,
        }