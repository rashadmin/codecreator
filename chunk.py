from spacy.lang.en import English
import pandas as pd
import faiss
from spacy.lang.en import English
from sentence_transformers import SentenceTransformer
import json
import numpy as np
import ast

class ChunkandEmbed:
    def __init__(self):
        self.filename = 'content_metadatas.csv'
        
    def approx_tokens(self,text: str) -> int:
        return max(1, len(text) // 4)

    def fix(self,c):
        data = ast.literal_eval(c)
        json_str = json.dumps(data)
        parsed = json.loads(json_str)
        return parsed
        
    def chunk_sentences(self,sentences, max_tokens=384):
        chunks = []
        current = []
        current_tokens = 0
    
        for s in sentences:
            t = self.approx_tokens(s)
            if current and current_tokens + t > max_tokens:
                chunks.append(" ".join(current))
                current = [s]
                current_tokens = t
            else:
                current.append(s)
                current_tokens += t
    
        if current:
            chunks.append(" ".join(current))
    
        return chunks


    def row_exploder(self,row, max_tokens=384):
        summary = row['summary']
        stringify = lambda x :''.join(v for v in x.values() if v is not None)
        summary = stringify(summary)
        if not isinstance(summary, str):
            return [row]
        nlp = English()
        config = {"punct_chars":[';','.','?']}
        nlp.add_pipe("sentencizer",config=config)
        sentences = list(nlp(summary).sents)
        sentences = [str(sentence) for sentence in sentences]
        chunks = self.chunk_sentences(sentences)
        rows = []
        for i, chunk in enumerate(chunks):
            new_row = row.copy()
            new_row["chunk"] = chunk
            new_row["chunk_id"] = i
            new_row["num_chunks"] = len(chunks)
            rows.append(new_row)
        return rows
    def apply_chunk(self):
        df = pd.read_csv(self.filename)
        stringify = lambda x :''.join(v for v in x.values() if v is not None)
        df.loc[df['semantic'], 'summary'] = (df.loc[df['semantic'], 'summary'].apply(lambda x: self.fix(x) if isinstance(x, str) else x))
        rows = []
        
        for idx, row in df[df['semantic']].iterrows():
            if row["semantic"] and self.approx_tokens(stringify(row["summary"])) > 384:
                rows.extend(self.row_exploder(row, max_tokens=384))
            else:
                row = row.copy()
                row['chunk'] = stringify(row["summary"])
                row["chunk_id"] = 0
                row["num_chunks"] = 1
                rows.append(row)
        
        chunked_df = pd.DataFrame(rows).reset_index(drop=True)
        chunked_df.drop(['semantic','directory','extension','decoded_text',
                         'content','summary','date_created','date_modified'],axis=1,inplace=True)
        chunked_dict = chunked_df.to_dict(orient='records')
        return chunked_dict



    def embedder(self):
        chunked_dict = self.apply_chunk()        
        embedding_model = SentenceTransformer(model_name_or_path="app/model/all_mpnet_v2_base/")
        embeddings = []
        for item in chunked_dict:
            embedding = embedding_model.encode(item['chunk'])
            item['embeddings'] = embedding
            embeddings.append(embedding)
        df = pd.DataFrame(chunked_dict)
        df.to_csv('embeddings_1.csv',index=False)
        return embeddings

    def create_index(self):
        embeddings = self.embedder()
        embeddings_v1 = np.array(embeddings) 
        index = faiss.IndexFlatL2(embeddings_v1.shape[1])
        index.add(embeddings_v1)
        faiss.write_index(index,'git_1.faiss')
        print('INFO : Index has been created')