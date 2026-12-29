import pandas as pd

errors = [
    {
        "id": "Q1",
        "expected": "80%",
        "actual": "80%",
        "error_type": "None"
    },
    {
        "id": "Q2",
        "expected": "2000",
        "actual": "2500",
        "error_type": "Generation Error"
    },
    {
        "id": "Q3",
        "expected": "12 days",
        "actual": "12 days",
        "error_type": "None"
    },
    {
        "id": "Q4",
        "expected": "June 30",
        "actual": "July 30",
        "error_type": "Hallucination"
    },
    {
        "id": "Q5",
        "expected": "9 AM-5 PM",
        "actual": "I don't know",
        "error_type": "Retrieval Error"
    }
]

df = pd.DataFrame(errors)

print(df)

print("\nError Summary:")
print(df["error_type"].value_counts())