## AGENT TOOLS

# it can be used to store function the agent can use instead of storing bulky code in the graph.py file
# it can also store tools
import faiss
from sentence_transformers import SentenceTransformer
import pandas as pd
from langchain.tools import tool
from typing_extensions import List

@tool
def retrieve_docs(index_filename: str, query: str, n_returns: int) -> List[str]:
    """
    Retrieve documents from a specified vector index that are most relevant to a given query.

    This function performs a similarity search against the provided vector index and returns
    up to `n_returns` documents ranked by relevance. When multiple law indexes are queried
    within a single prompt, the caller is responsible for ensuring that the total number of
    returned documents across all calls does not exceed 5.

    Args:
        index_filename (str):
            Name or path of the vector index to query, corresponding to a specific law domain
            (available law index : "tax_index.faiss", "labor_index.faiss").
        query (str):
            Natural language search query used for vector similarity matching.
        n_returns (int):
            Maximum number of documents to return from this index. May be less than 5 if
            other indexes are queried in the same prompt.

    Returns:
        List[str]:
            A list of document contents or excerpts, ordered by decreasing relevance.
            The list may contain fewer than `n_returns` items if insufficient matches are found.

    Raises:
        FileNotFoundError:
            If the specified index file cannot be located.
        ValueError:
            If `n_returns` is not a positive integer.
    """

    index = faiss.read_index(f'indexes/{index_filename}_index.faiss')
    embedding_model = SentenceTransformer(model_name_or_path="../model/all_mpnet_v2_base")
    query_embedding = embedding_model.encode(query).reshape(1, -1)
    d,i = index.search(x=query_embedding,k=n_returns)
    df = pd.read_csv(f'embeddings/{index_filename}_embeddings.csv')
    df['sentence'] = df['sentence'].str.replace('\xa0', ' ', regex=False)
    docs = df['sentence'][i.flatten()]
    print(i)
    return f" We found {n_returns} docs matching the query{query} and they are : {"\n\n".join(docs.tolist())}"

# retrieve_docs(index_filename='tax',query='My neighbor escaped paying tax',n_returns=5)

