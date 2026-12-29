"""Reusable RAG logic: search -> build the prompt -> ask the LLM.

Usage:
    assistant = RAGBase(index, openai_client)
    assistant.rag("Can I still join the course?")
"""

# Fixed part of the prompt: how the LLM should behave. Same for every question.
# The "I don't know" rule reduces invented answers (hallucinations).
INSTRUCTIONS = """
Your task is to answer questions from the course participants
based on the provided context.

Use the context to find relevant information and provide accurate
answers. If the answer is not found in the context,
respond with "I don't know."
"""

# Changing part of the prompt: {question} and {context} are filled in each time.
PROMPT_TEMPLATE = """
QUESTION: {question}

CONTEXT:
{context}
""".strip()


class RAGBase:
    """A question-answering assistant.

    It works with any index whose search() takes the same arguments, so we can
    swap minsearch (in memory) for sqlitesearch (on disk) without changes here.
    """

    def __init__(
        self,
        index,
        llm_client,
        instructions=INSTRUCTIONS,
        prompt_template=PROMPT_TEMPLATE,
        course="llm-zoomcamp",
        model="gpt-5.4-mini"
    ):
        self.index = index
        self.llm_client = llm_client
        self.instructions = instructions
        self.course = course
        self.prompt_template = prompt_template
        self.model = model

    def search(self, query, num_results=5):
        """R (Retrieval): find the FAQ entries most relevant to the question."""
        # Boost: a match in "question" counts 3x, a match in "section" only half.
        # Fields that aren't listed (here "answer") have a weight of 1.
        boost_dict = {"question": 3.0, "section": 0.5}

        # Filter: only look at the FAQ of our course
        filter_dict = {"course": self.course}

        return self.index.search(
            query,
            num_results=num_results,
            boost_dict=boost_dict,
            filter_dict=filter_dict
        )

    def build_context(self, search_results):
        """Turn the list of documents into one text that the LLM can read."""
        lines = []

        for doc in search_results:
            lines.append(doc["section"])
            lines.append("Q: " + doc["question"])
            lines.append("A: " + doc["answer"])
            lines.append("")  # empty line between documents

        return "\n".join(lines).strip()

    def build_prompt(self, query, search_results):
        """A (Augmented): put the question and the context together."""
        context = self.build_context(search_results)
        return self.prompt_template.format(
            question=query, context=context
        )

    def llm(self, prompt):
        """G (Generation): send the prompt to the LLM and return its answer."""
        input_messages = [
            {"role": "developer", "content": self.instructions},  # the rules
            {"role": "user", "content": prompt}                   # question + context
        ]

        response = self.llm_client.responses.create(
            model=self.model,
            input=input_messages
        )

        return response.output_text

    def rag(self, query):
        """The full pipeline: question in, answer out."""
        search_results = self.search(query)
        prompt = self.build_prompt(query, search_results)
        answer = self.llm(prompt)
        return answer
