import os
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from pathlib import PurePosixPath
import pandas as pd
from pydantic import BaseModel,Field
from typing_extensions import Optional,List,Dict
from functions import decode,ipynb_to_py

class File(BaseModel):
    # filename:str = Field(description='The exact filename extracted from the marker.')
    context : str = Field(description='What role this file plays in the overall system or application.')
    problem : str = Field(description=' What problem(s) this file is trying to solve.')
    key_decision:str = Field(description='Important architectural, design, or implementation decisions made in this file.')
    assumptions : str = Field(description='Assumptions the author made about: environment, infrastructure, usage patterns, external services')
    challenges : str = Field(description='Technical difficulties or risks evident in the implementation.')
    lessons:str = Field(description='Practical engineering lessons or best practices demonstrated by this file.')
    tools_or_frameworks_used : str = Field(description='Libraries, frameworks, or platforms used (e.g. Flask, SQLAlchemy, Redis, psycopg, LangGraph).')
    learning_resources : Optional[str] = Field(default=None,description='urated links or topics to learn the concepts used in this file. Include: Official documentation,High-quality tutorials, Concept names (if exact URLs are uncertain)')

class Repository(BaseModel):
    repository: Dict[str, File] = Field(description="Mapping of filename from extracted filename from the marker to its semantic summary")



class PrepareDoc:
    def __init__(self):
        self.filename ='content_metadatas.csv'
        
        self.prompt = '''You are given a single string that contains the contents of multiple source code files.
        The string follows this exact structure:
        - Each file starts with a marker:
          # ===== FILE: filename =====
        - Everything below that marker until the next marker belongs to that file.
        Your task is to:
        1. Detect and separate each file.
        2. For EACH file, extract:- filename and a 300 words semantic summary of the file content using the structured schema below.
        
        Do NOT merge files.Do NOT skip files. Do NOT hallucinate functionality not present in the file. Base your analysis strictly on the file’s content.
        ---
        ### 🔍 Semantic Summary Schema (REQUIRED)
        For each file, produce the following fields:
        - **filename** :The exact filename extracted from the marker, do not make another name only (filename).
        - **context** : What role this file plays in the overall system or application.
        - **problem** : What problem(s) this file is trying to solve.
        - **key_decisions** : Important architectural, design, or implementation decisions made in this file.
        - **assumptions**  : Assumptions the author made about: environment, infrastructure, usage patterns, external services
        - **challenges**  : Technical difficulties or risks evident in the implementation.
        - **lessons**  :Practical engineering lessons or best practices demonstrated by this file.
        - **tools_or_frameworks_used** : Libraries, frameworks, or platforms used (e.g. Flask, SQLAlchemy, Redis, psycopg, LangGraph).
        - **learning_resources**  :Curated links or topics to learn the concepts used in this file. Include: Official documentation,High-quality tutorials, Concept names (if exact URLs are uncertain)
        ---
        ### 📤 Output Format (STRICT)
        Return the result as a JSON array.
        Each element represents ONE file.
        Example structure:
        [{{"filename": "app/__init__.py","context": "...", "problem": "...", "key_decisions": ["...", "..."], "assumptions": ["...", "..."],
            "challenges": ["...", "..."], "lessons": ["...", "..."], "tools_or_frameworks_used": ["...", "..."],"learning_resources": [{{"topic": "...","links": ["..."]}}]}}]
        ---
        ### Constraints
        - Keep explanations concise but meaningful.
        - Prefer bullet points inside arrays.
        - Do not include code unless necessary for explanation.
        - If a field is not applicable, return an empty array ([]) — never null.
        ---
        ###  Input String:
        '''

    
    def merge_with_headers(self,paths, contents):
        blocks = []
        for p, c in zip(paths, contents):
            blocks.append(f"# ===== FILE: {p} =====\n{c}")
        return "\n\n".join(blocks)
    
    def merge_with_index(self,path,index):
        blocks = []
        for p, i in zip(path, index):
            blocks.append({p:i})
        return blocks  
    
    def get_semantic(self,semantic):
        blocks = []
        for s in semantic:
            blocks.append(s)
        return list(set(blocks))[0]

    def warmer(self):    
        df = pd.read_csv(self.filename)


        b =  df[df['directory']=='.'].copy()
        b.loc[:,'decoded_text'] = b.apply(lambda row: self.merge_with_headers([row["filename"]],[row["decoded_text"]],),axis=1)
        a = pd.concat([df[df['directory']!='.'].groupby(["repo","directory", "extension"], as_index=False).agg({
                  "decoded_text": lambda x: self.merge_with_headers(df.loc[x.index, "filename"], x),
                  "repo":set,
                  "content":lambda x : "\n\n".join(x),
                  "filename": lambda x:self.merge_with_index(df.loc[x.index,'filename'],x.index),
                  "date_created": "min",
                  "date_modified": "max",
                  "semantic":lambda x:self.get_semantic(df.loc[x.index,'semantic'])
              }),b])
        return a


    def generate_summary(self):
        count=0
        df = pd.read_csv(self.filename)
        df["directory"] = df["filename"].apply(lambda p: str(PurePosixPath(p).parent))
        df["extension"] = df["filename"].apply(lambda p: PurePosixPath(p).suffix.lower())
        df['decoded_text']=df.apply(lambda x : ipynb_to_py(decode(x['content'])) if x['extension']=='.ipynb' else decode(x['content']),axis=1)
        df.to_csv(f'{self.filename}',index=False)
        a = self.warmer()
        for i in range(a.shape[0]):
            if (not a.iloc[i]['semantic']) and (count<10):
                print(i)
                os.environ["GOOGLE_API_KEY"] = ""
                llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
                prompt_template = ChatPromptTemplate([('system',self.prompt),('human','{text_string}')])
                file_prompt = prompt_template.invoke({'text_string':a.iloc[i]['decoded_text']})
                structured_llm = llm.with_structured_output(schema=Repository)
                extracted_summary = structured_llm.invoke(file_prompt)
                if type(a.iloc[i]['repo'])==set:
                    repo = list(a.iloc[i]['repo'])[0]
                else:
                    repo = a.iloc[i]['repo']
                summaries = extracted_summary.model_dump()['repository']
                for filename, summary in summaries.items():
                    mask = (df['filename'] == filename) & (df['repo'] == repo)
                    df.loc[mask, ['summary', 'semantic']] = [summary, True]
                count+=1
        df.to_csv(f'{self.filename}',index=False)