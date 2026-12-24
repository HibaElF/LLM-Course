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
