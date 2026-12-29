
import streamlit as st
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.title("Efficient TF-IDF Document Search")
st.write("Manage high-dimensional TF-IDF matrix efficiently")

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

# Create memory-efficient sparse TF-IDF matrix
vectorizer = TfidfVectorizer(
    max_features=5000,
    stop_words="english"
)

tfidf_matrix = vectorizer.fit_transform(documents)

st.write("Matrix Shape:", tfidf_matrix.shape)
st.write("Matrix Type:", type(tfidf_matrix).__name__)
st.write("Memory Usage:", tfidf_matrix.data.nbytes, "bytes")

query = st.text_input(
    "Enter your question:",
    placeholder="Example: What is the attendance requirement?"
)

if st.button("Search Documents"):

    if query.strip():

        query_vector = vectorizer.transform([query])

        similarity_scores = cosine_similarity(
            query_vector,
            tfidf_matrix
        )[0]

        results = pd.DataFrame({
            "Document": documents,
            "Similarity Score": similarity_scores
        })

        results = results.sort_values(
            by="Similarity Score",
            ascending=False
        )

        st.subheader("Top 3 Results")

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
