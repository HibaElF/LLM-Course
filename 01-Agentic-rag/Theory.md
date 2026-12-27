# Intro

what is an llm ? and what problems does it have?
an LLM is a large langague model that was trained on almost all the data on the internet. and it can continue frases like autocomplete in VScode and also answers questions like in chatGPT

problem is that if you ask it about something that didnt exist in its training dataset it can give a wrong answer 

that s why we introduce RAG

# environment set up

pip install uv

uv is a python manager

uv init

uv add requests minsearch openai jupyter python-dotenv

This installs:

requests - to fetch the FAQ dataset from the internet
minsearch - a simple in-memory search engine for indexing and searching text
openai - the OpenAI API client for calling the LLM
jupyter - the notebook environment where we'll write and run code
python-dotenv - to load API keys from a .env file

in the notebook

!uv pip install python-dotenv
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
openai_client = OpenAI()

# What is RAG
RAG helps inject information that LLM doesn't have to give, information that will help it give better answers

# RAG Helper
In the previous lessons, we built the RAG flow piece by piece - search, then the prompt, then the LLM call. The pipeline works, but every time we want to use it, we need to repeat the same code.

We'll use this code throughout the course, so let's put it into two reusable files:

ingest.py - loading data and building the search index
rag_helper.py - the RAG logic (search, prompt, LLM)
Then in notebooks, we just import from these files and use them.

# Data ingestion 

we want to change the way we ingest data

with minsearch loads data and builds the search index at startup, for a small data set is fine but if the data set grows it will become slow because minsearch is in memory. it has another problem that When you stop the process, the data disappears, so you re-index every time you restart. That's wasteful if indexing is slow or the data takes time to prepare. so we want persistent search

So we separate ingestion from querying. One process writes the data to a persistent search index. Another process reads from it. The two run independently and only share the index between them.

The index survives restarts, so we ingest once and query as often as we like. This is the ingestion step from data engineering. We move data from its source into a target system the application can use.

![alt text](image.png)

persistant_rag_ingest.ipynb