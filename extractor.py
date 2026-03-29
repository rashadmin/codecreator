from langchain_core.prompts import ChatPromptTemplate
import os
from langchain.chat_models import init_chat_model
class Extractor:
    def __init__(self):
        
        self.prompt_template = '''
        TEMPLATE METADATA:
        {metadata}
        
        ANCHOR CONTENT:
        {anchor_json}
        
        RELATED CONTEXT:
        {relations_json}
        
        TASK:
        Extract structured information according to the selected template intent.
        
        Important guidance:
        - The anchor is the primary signal.
        - Relations are supporting or reinforcing signals.
        - The hook should reflect the main insight, problem, or signal.
        - Supporting fields should be grounded in the relations where appropriate.
        - The closing field should reflect broader reflection only if justified by the context.
        '''

    def extract(self,context,meta_data,class_schema):
        os.environ["GOOGLE_API_KEY"] = "..."
        llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
        prompt = ChatPromptTemplate([('system',self.prompt_template),('human','extract')])
        prompter = prompt.invoke({'anchor_json':context['anchor'],'relations_json':context['relations'],'metadata':meta_data})
        
        structured_llm = llm.with_structured_output(schema=class_schema)
        extracted_result = structured_llm.invoke(prompter)
        return extracted_result.model_dump()