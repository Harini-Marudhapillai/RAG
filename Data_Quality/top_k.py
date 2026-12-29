documents = [
    "Attendance requirement is 80%.",
    "Exam fee is Rs. 2000.",
    "Library timing is 9 AM to 5 PM.",
    "Admission deadline is June 30.",
    "Students need an identity card."
]

def retrieve_documents(query, k):
    # Simple keyword-based demonstration
    results = [
        doc for doc in documents
        if any(word.lower() in doc.lower()
               for word in query.split())
    ]

    return results[:k]


query = "What is the attendance requirement?"

for k in [1, 2, 3, 5]:
    results = retrieve_documents(query, k)

    print("\nTop K:", k)
    print(results)