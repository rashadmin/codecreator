# import re
# import fitz
# import faiss
# from glob import glob
# from spacy.lang.en import English
# import pandas as pd
# from sentence_transformers import SentenceTransformer



# def open_read_pdf(filename):
#     docs = fitz.open(filename)
#     pages = [{'source':docs.name.split('/')[-1],'page_number':page+1,'char_count':len(content.get_text()),'word_count':len(content.get_text().split(' ')),
#             'token_count':len(content.get_text())/4,'sentence_count':len(content.get_text().split('.')),'text':content.get_text().replace('\n',' ').strip(),}
#              for page,content in enumerate(docs)]
#     return pages

# def create_sources():# add filename varible instead of hardcoding it
#     files = glob('/content/drive/MyDrive/tax/*')
#     all_sources = []
#     for file in files:
#         all_sources.extend(open_read_pdf(file))
#     return all_sources

# def further_editing(all_sources):
#     nlp = English()
#     config = {"punct_chars":[';','.','?']}
#     nlp.add_pipe("sentencizer",config=config)
#     for item in all_sources:
#         sentences = list(nlp(item['text']).sents)
#         sentences = [str(sentence) for sentence in sentences]
#         item['sentences'] = sentences
#         item['spacy_sentences_count']= len(sentences)
#         item['sentence_chunks'] = chunking(sentences)
#         item['chunks_count'] = len(item['sentence_chunks'])
#     return all_sources

# def chunking(sentence,slice_size=5):
#     return [sentence[i:i+slice_size] for i in range(0,len(sentence),slice_size)]

# def page_to_chunk(all_sources)
#     sentences = []
#     for source in all_sources:
#         for sentence in source['sentence_chunks']:
#             key_map = {'source':source['source'],'page_number':source['page_number']}
#             key_map['sentence_count'] = len(sentence)
#             joined_sentence_chunk = "".join(sentence).replace("  ", " ").strip()
#             joined_sentence_chunk = re.sub(r'\.([A-Z])', r'. \1', joined_sentence_chunk)
#             key_map['sentence'] = joined_sentence_chunk
#             key_map['token_count'] = len(key_map['sentence'])/4
#             key_map['char_count'] = len(key_map['sentence'])
#             key_map['word_count'] = len(key_map['sentence'].split(' '))
#             sentences.append(key_map)
#     return sentences
# def embedder(sentences):
#     embedding_model = SentenceTransformer(model_name_or_path="all-mpnet-base-v2")
#     embeddings = []
#     for item in sentences:
#         embedding = embedding_model.encode(item['sentence'])
#         item['embeddings'] = embedding
#         embeddings.append(embedding)
#     df = pd.DataFrame(sentences)
#     df.to_csv('embeddings.csv',index=False)
#     return sentences

# def create_index(embeddings):
#     embeddings_v1 = np.array(embeddings) 
#     index = faiss.IndexFlatL2(embeddings_v1.shape[1])
#     index.add(embeddings_v1)
#     faiss.write_index(index,'tax_index.faiss')
#     print('INFO : Index has been created')