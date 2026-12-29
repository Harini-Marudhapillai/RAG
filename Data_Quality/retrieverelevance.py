from sklearn.metrics import precision_score, recall_score

# 1 = relevant, 0 = irrelevant

actual_relevance = [1, 1, 0, 1, 0]

retrieved_relevance = [1, 0, 0, 1, 0]

precision = precision_score(
    actual_relevance,
    retrieved_relevance,
    zero_division=0
)

recall = recall_score(
    actual_relevance,
    retrieved_relevance,
    zero_division=0
)

print("Precision:", precision)
print("Recall:", recall)