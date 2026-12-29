"""Load the FAQ data and build an in-memory search index.

This is the "prepare first" half of RAG: documents -> index.
Used by rag_cleaned.ipynb and persistant_rag_ingest.ipynb.
"""

import requests
from minsearch import Index


def load_faq_data():
    """Download the FAQ entries of all courses and return them as one list.

    Each document is a dictionary with: id, course, section, question, answer.
    """
    # This file doesn't hold the questions. It lists the courses and where
    # to find the FAQ file of each one.
    docs_url = "https://datatalks.club/faq/json/courses.json"
    response = requests.get(docs_url)
    response.raise_for_status()  # stop with a clear error if the download failed
    courses_raw = response.json()

    documents = []
    url_prefix = "https://datatalks.club/faq"

    # Download the FAQ of each course and collect everything in one list
    for course in courses_raw:
        course_url = f"""{url_prefix}{course["path"]}"""
        course_response = requests.get(course_url)
        course_response.raise_for_status()
        course_data = course_response.json()

        # extend adds the items one by one (append would add a list inside the list)
        documents.extend(course_data)

    return documents


def build_index(documents):
    """Build a minsearch index. It lives in memory, so it is lost on restart."""
    index = Index(
        text_fields=["question", "section", "answer"],  # searched by words
        keyword_fields=["course"]                       # exact match, for filtering
    )
    index.fit(documents)
    return index
