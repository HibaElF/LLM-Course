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

# Part 2: function calling
 
## Why RAG is not always enough
 
RAG searches once, with the exact words of the user. With the typo "Olama", the search didn't find the Ollama entries, and there was no second chance.
 
| | RAG | Agent |
|---|---|---|
| Who decides | The developer | The LLM |
| Search | Always once, with the user's exact words | When the LLM wants, with its own query |
| If the results are bad | The answer is bad | It can try again |
 
**Function calling** is the mechanism that makes agents possible: we tell the LLM which functions exist, and it can ask us to run them.
 
## The steps
 
| Step | Who | Code |
|---|---|---|
| 1. Describe the function in JSON | Us | `search_tool = {...}` |
| 2. Send the question and the tool | Us | `tools=[search_tool]` |
| 3. Ask for a function call | LLM | `call = response.output[0]` |
| 4. Run the function | Us | `search(**json.loads(call.arguments))` |
| 5. Add the request and the result to the history | Us | `messages.append(...)` twice |
| 6. Send the entire history | Us | `input=messages` |
| 7. Write the answer | LLM | `response.output_text` |
 
## Key concepts
 
- **The LLM never runs the function.** It only asks, and our code runs it.
- **The description matters.** The LLM can't see our Python code, only the JSON description.
- **LLMs are stateless.** We send the question, the request and the result every time.
- **`call_id`** connects a result with the request it answers.
- **Cost:** using a tool needs at least two requests, and we pay for both. The last one alone cost about $0.0008.
- **We don't have a full agent yet.** We did one call by hand. An agent repeats these steps in a **loop** until it can answer.
 
# Review
 
## Mistakes to remember
 
1. **A filter that did nothing.** I created `filter_dict` but didn't pass it to `index.search()`. There was no error, only results from the wrong courses. *If an answer is bad, check the search results first.*
2. **A comma at the end.** `x = {"a": 1},` is a tuple, not a dictionary.
3. **Ingesting twice.** With an index on disk, running `add` again creates duplicates. Use `index.clear()` first.
4. **"Missing credentials".** Call `load_dotenv()` before `OpenAI()`, and never commit `.env`.
5. **Sending only the function result.** The API gives the error "No tool call found". Send the entire history.
6. **Old prices and numbers typed by hand.** My cost was about 6 times too low. Use `response.usage` and check the current price of the model.
 
## Files, in reading order
 
1. `Notebook.ipynb`: RAG built step by step
2. `ingest.py` and `rag_helper.py`: the same code, reusable
3. `rag_cleaned.ipynb`: RAG in a few lines, index in memory
4. `persistant_rag_ingest.ipynb`: save the index on disk
5. `persistant_rag_cleaned.ipynb`: ask questions using that index
6. `agents.ipynb`: function calling step by step
 
`Theory.md` has my lesson notes, and `image.png` is the diagram of the whole system.
 
## Test yourself
 
1. What does each letter of RAG do in this project?
2. Why don't we send all 1525 documents to the LLM?
3. What is the difference between filtering and boosting?
4. The FAQ changes. What do you need to update?
5. The assistant gives a wrong answer. What do you check first?
6. Who runs the `search` function: the LLM or our code?
7. Why do we send the entire history again after running the function?
8. What is missing in `agents.ipynb` to have a real agent?
 
<details>
<summary>Answers</summary>
 
1. R searches the FAQ, A adds the results to the prompt, and G is the LLM writing the answer.
2. It would be slow and expensive, and most of them have nothing to do with the question.
3. Filtering removes the documents that don't match. Boosting keeps them all but changes their order.
4. The index: run the ingestion again. The LLM doesn't change.
5. The search results. With the wrong context, even a good LLM gives a wrong answer.
6. Our code. The LLM only asks for it, with a name and arguments.
7. The LLM is stateless: it doesn't remember the question or its own request.
8. A loop that keeps calling tools until the LLM has enough information to answer.
 
</details>
 
 # Part 3: the agentic loop
 
**Agent = LLM + tools + instructions + loop.**
 
## How the loop works
 
```
1. Send the entire history to the LLM
2. Save its response in the history
3. Did it ask for functions?
     yes -> run them, save the results, go back to 1
     no  -> it is the final answer, stop
```
 
In code, this is `agent_loop()`. The variable `has_function_calls` decides if there is another round.
 
## Key concepts
 
- **The LLM decides how many searches to do.** For "what is queen gambit?" it tried three searches and then refused to answer. We never wrote that number.
- **Several calls in one round.** `response.output` is a list, so we go through all the items.
- **Instructions control the agent.** They say how to search ("make multiple searches") and what not to do ("only use facts from the FAQ").
- **Results are not always relevant.** A search can return entries that only share a common word, like "course". The LLM has to judge them.
- **Each question starts from zero.** The history is created inside `agent_loop()`, so it doesn't remember the previous question.
- **Every round costs money,** and the history gets longer each time. A real agent needs a maximum number of iterations. Ours doesn't have one yet.
 
## ToyAIKit
 
A small library for building AI assistants, with the loop already written:
 
| By hand | ToyAIKit |
|---|---|
| `search_tool = {...}` | `Tools().add_tool(search)`: uses the name, types and docstring |
| `make_call()` | Done by `Tools` |
| `agent_loop()` | `runner.loop(prompt=...)` |
 
Good to know: write the loop by hand once to understand it, then use a library.
 
# Review
 
## Mistakes to remember
 
1. **A filter that did nothing.** I created `filter_dict` but didn't pass it to `index.search()`. There was no error, only results from the wrong courses. *If an answer is bad, check the search results first.*
2. **A comma at the end.** `x = {"a": 1},` is a tuple, not a dictionary.
3. **Ingesting twice.** With an index on disk, running `add` again creates duplicates. Use `index.clear()` first.
4. **"Missing credentials".** Call `load_dotenv()` before `OpenAI()`, and never commit `.env`.
5. **Sending only the function result.** The API gives the error "No tool call found". Send the entire history.
6. **Old prices and numbers typed by hand.** My cost was about 6 times too low. Use `response.usage` and check the current price of the model.
7. **Running notebook cells in a different order.** The outputs were mixed and hard to understand. Before saving, use Restart and Run All.
 
## Files, in reading order
 
1. `Notebook.ipynb`: RAG built step by step
2. `ingest.py` and `rag_helper.py`: the same code, reusable
3. `rag_cleaned.ipynb`: RAG in a few lines, index in memory
4. `persistant_rag_ingest.ipynb`: save the index on disk
5. `persistant_rag_cleaned.ipynb`: ask questions using that index
6. `agents.ipynb`: function calling step by step
7. `agentic_loop.ipynb`: the agent, by hand and with ToyAIKit
 
`Theory.md` has my lesson notes, and `image.png` is the diagram of the whole system.
 
## Test yourself
 
1. What does each letter of RAG do in this project?
2. Why don't we send all 1525 documents to the LLM?
3. What is the difference between filtering and boosting?
4. The FAQ changes. What do you need to update?
5. The assistant gives a wrong answer. What do you check first?
6. Who runs the `search` function: the LLM or our code?
7. Why do we send the entire history again after running the function?
8. What is missing in `agents.ipynb` to have a real agent?
9. How does the loop know when to stop?
10. Why should an agent have a maximum number of iterations?
11. What does ToyAIKit read from our function to create its description?
 
<details>
<summary>Answers</summary>
 
1. R searches the FAQ, A adds the results to the prompt, and G is the LLM writing the answer.
2. It would be slow and expensive, and most of them have nothing to do with the question.
3. Filtering removes the documents that don't match. Boosting keeps them all but changes their order.
4. The index: run the ingestion again. The LLM doesn't change.
5. The search results. With the wrong context, even a good LLM gives a wrong answer.
6. Our code. The LLM only asks for it, with a name and arguments.
7. The LLM is stateless: it doesn't remember the question or its own request.
8. A loop that keeps calling tools until the LLM has enough information to answer.
9. The response has no function calls, only a message.
10. If the LLM never stops asking for functions, the loop never ends, and we pay for every round.
11. The name, the types of the arguments and the docstring.
 
</details>