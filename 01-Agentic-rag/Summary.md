# Module 1, part 1: RAG summary

## The idea in 30 seconds

An LLM answers from what it learned in training. It doesn't know our private or recent data, and it can invent answers.

**RAG (Retrieval-Augmented Generation)** gives it the right information to read first. It's like an open-book exam: the LLM stays the same, only its input gets better.

```
Prepare first:       documents -> index
For each question:   question -> search -> prompt -> LLM -> answer
                                 (R)       (A)       (G)
```

## The pieces

| Step | What it does | Function |
|---|---|---|
| Ingestion | Download the FAQ (1525 entries, all courses) | `load_faq_data()` |
| Index | Prepare the data for fast search | `build_index()` |
| **R** - Search | Find the 5 most relevant entries | `search()` |
| **A** - Prompt | Join the question and those entries | `build_context()`, `build_prompt()` |
| **G** - LLM | Write the answer | `llm()` |
| Everything | Run R, A and G in order | `rag()` |

## Key concepts

**Search**
- **Text fields** (`question`, `section`, `answer`) are searched by words.
- **Keyword fields** (`course`) need an exact match and are used to filter.
- **Boosting** gives more weight to some fields. The default is 1.
- We don't send all the documents, because that would be slow and expensive.

**Prompt**
- **Instructions** (role `developer`): how the LLM should behave. Always the same.
- **User prompt** (role `user`): the question and the context. Different each time.
- The rule *"If the answer is not in the context, say I don't know"* reduces invented answers.

**LLM**
- It has no memory. It only sees what we send in each request.
- We pay per **token**, for input and output. One question cost about $0.0008.

## In memory or on disk?

| | `minsearch` | `sqlitesearch` |
|---|---|---|
| Where the index is | In memory | In a file (`faq.db`) |
| After a restart | Lost, must be built again | Still there |
| Good for | Small data, experiments | Data that is bigger or slow to prepare |

With an index on disk, we split the work in two: **ingestion** writes the index, and the **assistant** reads it. `RAGBase` works with both, because their `search()` takes the same arguments.

## Mistakes to remember

1. **A filter that did nothing.** I created `filter_dict` but didn't pass it to `index.search()`. There was no error, only results from the wrong courses. *If an answer is bad, check the search results first.*
2. **A comma at the end.** `x = {"a": 1},` is a tuple, not a dictionary.
3. **Ingesting twice.** With an index on disk, running `add` again creates duplicates. Use `index.clear()` first.
4. **"Missing credentials".** Call `load_dotenv()` before `OpenAI()`, and never commit `.env`.

## Files, in reading order

1. `Notebook.ipynb`: RAG built step by step
2. `ingest.py` and `rag_helper.py`: the same code, reusable
3. `rag_cleaned.ipynb`: RAG in a few lines, index in memory
4. `persistant_rag_ingest.ipynb`: save the index on disk
5. `persistant_rag_cleaned.ipynb`: ask questions using that index

`Theory.md` has my lesson notes, and `image.png` is the diagram of the whole system.

## Test yourself

1. What does each letter of RAG do in this project?
2. Why don't we send all 1525 documents to the LLM?
3. What is the difference between filtering and boosting?
4. The FAQ changes. What do you need to update?
5. The assistant gives a wrong answer. What do you check first?

<details>
<summary>Answers</summary>

1. R searches the FAQ, A adds the results to the prompt, and G is the LLM writing the answer.
2. It would be slow and expensive, and most of them have nothing to do with the question.
3. Filtering removes the documents that don't match. Boosting keeps them all but changes their order.
4. The index: run the ingestion again. The LLM doesn't change.
5. The search results. With the wrong context, even a good LLM gives a wrong answer.

</details>