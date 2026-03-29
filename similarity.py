import numpy as np
import pandas as pd
import faiss
from sentence_transformers import SentenceTransformer

def similarity_search(query,max_k=20):
    min_k=5
    # loads file and model
    index=faiss.read_index('git.faiss')
    embedding_model = SentenceTransformer(model_name_or_path="app/model/all_mpnet_v2_base/")
    embedding_df = pd.read_csv('embeddings.csv')
    df = pd.read_csv('content_metadata.csv')
    #encode query
    embedding = embedding_model.encode(query).reshape(1, -1)
    while min_k<=max_k:
        d,i=index.search(embedding,min_k)
        id_to_mask = (embedding_df.iloc[i[0]]['repo']+'-'+embedding_df.iloc[i[0]]['filename']).values
        result = df[(df['repo']+'-'+df['filename']).isin(id_to_mask)]
        if len(result['repo'].unique())>=5:
            break
        else:
            min_k+=1
    result = result.copy() 
    result['sort_key'] = (result['repo'].astype(str) + '-' + result['filename'].astype(str))
    order_map = {v: i for i, v in enumerate(id_to_mask)}
    result['sort_rank'] = result['sort_key'].map(order_map)
    result_sorted = (result.sort_values('sort_rank', na_position='last').drop(columns=['sort_key', 'sort_rank']))
    return result_sorted
def enforce_diversity(result):    
    index_to_keep = []
    repo_selected = []
    
    while len(index_to_keep) < 5 and len(index_to_keep) < result.shape[0]:
        for idx, row in result.iterrows():
    
            if len(index_to_keep)>=result.shape[0]:
                break
            if len(index_to_keep) >= 5:
                break
    
    
            if idx in index_to_keep:
                pass
            elif row['repo'] not in repo_selected:
                index_to_keep.append(idx)
                repo_selected.append(row['repo'])
            elif len(repo_selected) == result['repo'].nunique():
                index_to_keep.append(idx)
    return result.loc[index_to_keep][['filename','summary']]