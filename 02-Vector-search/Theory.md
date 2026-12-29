# why vectory search
before when we looked for a word we needed to find the exact word we were looking by lexic not by meaning that is text search.

But look at these two questions:

"Can I still join the course after the start date?"
"Is it possible to enroll late?"
They mean the same thing, yet they share almost no words. A keyword engine struggles to match them. We need something that works on meaning, not on the exact words.

That something is vector search. Instead of matching words, it matches ideas.

![alt text](image.png)

# Vector Search process

We run vector search in two stages.

* Offline (indexing): we convert all documents into vectors (arrays of numbers) and store them in an index.
* Online (querying): we convert the user's query into a vector with the same model, then find the closest document vectors by similarity.

An embedding model produces these vectors. It's a neural network trained to capture meaning, so texts that mean similar things land on similar vectors. We measure how close two vectors are with a distance metric. The most common one is cosine similarity.

Cosine similarity measures the angle between two vectors:

* Vectors pointing in the same direction: similarity close to 1 (similar)
* Vectors at right angles: similarity close to 0 (unrelated)
* Vectors pointing in opposite directions: similarity close to -1 (opposite meaning)

The larger the cosine similarity, the more similar the two texts are in meaning.

# Embeddings

Turning text into vectors of numbers. 

This idea comes from word2vec. The model learns to place words as points in a multi-dimensional space. Words with similar meanings land close to each other.

The model encodes the whole sentence, not the words in isolation. So it can tell apart the same word in different contexts.

Take the word "judge." In "the judge ruled out the possibility of crime" (legal) it gets one vector. In "LLM-as-a-judge approach to evaluate LLMs" (ML evaluation) it gets a different one. The surrounding context changes the embedding.

So an embedding model takes text in and returns a fixed-length array of numbers. We train it so that texts with similar meanings get similar vectors

we are using sentence transformers

