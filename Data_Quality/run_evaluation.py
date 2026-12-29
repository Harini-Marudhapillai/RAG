import streamlit as st
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Application title
st.title("TF-IDF Document Search")
st.write("Search relevant documents using TF-IDF and Cosine Similarity")

# Sample document collection
documents = [
    "Students must maintain 80% attendance to become eligible for examinations.",
    "The examination fee is Rs. 2000.",
    "Employees receive 12 casual leave days every year.",
    "The college library opens at 9 AM and closes at 5 PM.",
    "The semester examination starts on June 30.",
    "Students must submit assignments before the deadline.",
    "The admission fee is Rs. 5000.",
    "The college provides computer science and information technology courses."
]

# Convert documents into TF-IDF vectors
vectorizer = TfidfVectorizer()

tfidf_matrix = vectorizer.fit_transform(documents)

# User input
query = st.text_input(
    "Enter your question:",
    placeholder="Example: What is the attendance requirement?"
)

# Search button
if st.button("Search Documents"):

    if query.strip():

        # Convert query into TF-IDF vector
        query_vector = vectorizer.transform([query])

        # Calculate cosine similarity
        similarity_scores = cosine_similarity(
            query_vector,
            tfidf_matrix
        )[0]

        # Create results DataFrame
        results = pd.DataFrame({
            "Document": documents,
            "Similarity Score": similarity_scores
        })

        # Sort by relevance
        results = results.sort_values(
            by="Similarity Score",
            ascending=False
        )

        st.subheader("Search Results")

        # Display top 3 documents
        for index, row in results.head(3).iterrows():

            st.write("Document:", row["Document"])

            st.progress(float(row["Similarity Score"]))

            st.write(
                "Similarity Score:",
                round(row["Similarity Score"], 4)
            )

            st.divider()

    else:
        st.warning("Please enter a question.")