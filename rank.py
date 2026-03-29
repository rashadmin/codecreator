from langchain_core.prompts import ChatPromptTemplate
import os
from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field
from typing import Dict, Optional

class IntentScore(BaseModel):
    score: float = Field(..., ge=0, le=1)
    evidence: Optional[str]

class IntentScores(BaseModel):
    learning: IntentScore
    problem_insight: IntentScore
    design_decision: IntentScore
    reflection: IntentScore
    documentation: IntentScore
    resource_sharing: IntentScore
    system_pattern: IntentScore
    question_prompt: IntentScore

class rank_and_score:
    def __init__(self,context):
        self.prompt_template = '''You are scoring the semantic dominance of the following content. 
        For each intent (learning, problem_insight, design_decision, reflection, documentation, resource_sharing, system_pattern, question_prompt):
        
        1. Assign a score between 0 and 1, where 0 = not relevant, 1 = dominant.
        2. Base the score on the strength and emphasis of the content, not the presence of fields.
        3. Provide a short evidence phrase explaining why you gave this score.
        
        Return JSON in this format:
        {{
          "learning": {{"score": float, "evidence": str}},
          "problem_insight": {{"score": float, "evidence": str}},
          ...
        }}
        The file is : 
        '''
        self.context = context
    def rank(self):
        os.environ["GOOGLE_API_KEY"] = ""
        llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
        prompt = ChatPromptTemplate([('system',self.prompt_template),('human','{context}')])
        prompter = prompt.invoke({'context':self.context})
        
        structured_llm = llm.with_structured_output(schema=IntentScores)
        ranking_result = structured_llm.invoke(prompter)
        return ranking_result.model_dump()

    def get_dominant_intent(self):
        scores = self.rank()
        dominant_intent = max(scores, key=lambda k: scores[k]['score'])
        confidence = scores[dominant_intent]['score']
        return dominant_intent,confidence