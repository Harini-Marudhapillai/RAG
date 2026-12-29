import pandas as pd

data = [
    {
        "question": "What is the attendance requirement?",
        "expected_answer": "80%",
        "retrieved_documents": [
            "Students must maintain 80% attendance.",
            "The library opens at 9 AM."
        ],
        "actual_answer": "Students must maintain 80% attendance."
    },
    {
        "question": "What is the exam fee?",
        "expected_answer": "2000",
        "retrieved_documents": [
            "The examination fee is Rs. 2000.",
            "The admission fee is Rs. 5000."
        ],
        "actual_answer": "The exam fee is Rs. 2500."
    },
    {
        "question": "How many casual leave days?",
        "expected_answer": "12 days",
        "retrieved_documents": [
            "Employees receive 12 casual leave days.",
            "Students receive 10 holidays."
        ],
        "actual_answer": "Employees receive 12 casual leave days."
    }
]

df = pd.DataFrame(data)

df.to_csv("evaluation_dataset.csv", index=False)

print(df)