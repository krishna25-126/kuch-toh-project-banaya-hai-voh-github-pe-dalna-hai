import csv
from collections import defaultdict

CSV_FILE = "judge_evaluation_20260705_150450.csv"

results = []
with open(CSV_FILE, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        results.append(row)

# organize by judge tier
by_judge = defaultdict(list)
for r in results:
    by_judge[r["judge_tier"]].append(r["complexity"])

print("=" * 60)
print("JUDGE EVALUATION RESULTS")
print("=" * 60)

for tier in ["low", "medium", "high"]:
    ratings = by_judge[tier]
    low_c    = ratings.count("low")
    medium_c = ratings.count("medium")
    high_c   = ratings.count("high")
    print("\nJudge: " + tier.upper())
    print("  Low    : " + str(low_c) + " tasks  (" + str(round(low_c/len(ratings)*100)) + "%)")
    print("  Medium : " + str(medium_c) + " tasks  (" + str(round(medium_c/len(ratings)*100)) + "%)")
    print("  High   : " + str(high_c) + " tasks  (" + str(round(high_c/len(ratings)*100)) + "%)")

# agreement analysis
tasks = list(set(r["task_number"] for r in results))
agree_count = 0
disagree_tasks = []

for task_num in tasks:
    task_results = [r for r in results if r["task_number"] == task_num]
    ratings = list(set(r["complexity"] for r in task_results))
    title = task_results[0]["title"]
    if len(ratings) == 1:
        agree_count += 1
    else:
        all_ratings = {r["judge_tier"]: r["complexity"] for r in task_results}
        disagree_tasks.append((title, all_ratings))

print("\n" + "=" * 60)
print("AGREEMENT ANALYSIS")
print("=" * 60)
print("All 3 judges agreed : " + str(agree_count) + "/100 tasks")
print("Disagreed           : " + str(100 - agree_count) + "/100 tasks")

print("\nTop disagreements:")
for title, ratings in disagree_tasks[:15]:
    print("  " + title[:40].ljust(42) +
          "L=" + ratings.get("low","?") + " " +
          "M=" + ratings.get("medium","?") + " " +
          "H=" + ratings.get("high","?"))