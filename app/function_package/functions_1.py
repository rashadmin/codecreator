# import pandas as pd
# from functions import create_sources,further_editing,page_to_chunk,embedder,create_index

# def create_embedding():
#     all_sources = create_sources()
#     all_sources = further_editing(all_sources)
#     sentences = page_to_chunk(all_sources)
#     df = pd.DataFrame(sentences)
#     df = df[df['token_count']>30]
#     sentences = df.to_dict(orient='records')
#     embeddings = embedder(sentences)
#     index=create_index(embeddings)