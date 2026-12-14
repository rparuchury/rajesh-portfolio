"""Compare a rule baseline and logistic regression on synthetic card data."""
import argparse
import csv
import random
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def generate(count, seed):
    rng = random.Random(seed)
    rows, labels = [], []
    for _ in range(count):
        fraud = rng.random() < 0.12
        amount_ratio = rng.lognormvariate(0.70 if fraud else 0.05, 0.65)
        recent_count = rng.randint(1, 8 if fraud else 5)
        first_time_merchant = int(rng.random() < (0.65 if fraud else 0.25))
        rows.append([amount_ratio, recent_count, first_time_merchant])
        labels.append(int(fraud))
    return rows, labels


def rule_score(features):
    amount_ratio, recent_count, new_merchant = features
    return 2 * (amount_ratio > 2.5) + (recent_count >= 5) + new_merchant


def evaluate(scores, labels, budget):
    alerts = sorted(range(len(scores)), key=lambda index: (-scores[index], index))[:budget]
    caught = sum(labels[index] for index in alerts)
    return alerts, {"alerts": len(alerts), "fraud_caught": caught,
                    "legitimate_flagged": len(alerts) - caught,
                    "precision": round(caught / len(alerts), 3),
                    "recall": round(caught / sum(labels), 3) if sum(labels) else 0}


def main(output):
    train, train_labels = generate(1600, seed=17)
    test, test_labels = generate(600, seed=49)
    model = make_pipeline(StandardScaler(), LogisticRegression(random_state=17))
    model.fit(train, train_labels)
    scores = model.predict_proba(test)[:, 1]
    _, baseline = evaluate([rule_score(row) for row in test], test_labels, budget=60)
    selected, results = evaluate(scores, test_labels, budget=60)
    print("Rules:", baseline)
    print("Model:", results)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["transaction_id", "model_score", "amount_ratio", "recent_count", "new_merchant"])
        for index in selected:
            writer.writerow([f"DEMO-{index:04}", round(scores[index], 4), *test[index]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("output/fraud_review.csv"))
    main(parser.parse_args().output)
