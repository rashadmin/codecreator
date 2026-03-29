from langchain_core.prompts import ChatPromptTemplate
import os
from langchain.chat_models import init_chat_model
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter
from functions import *
import pandas as pd
class PostGenerator:
    def __init__(self):
        self.prompt_template = '''
            TEMPLATE METADATA:
            {template_metadata}
            
            SELECTED TONE:
            {tone}
            
            TONE WRITING RULES:
            {tone_writing_rules}
            
            STRUCTURED CONTENT:
            {extracted_data}
            
            WRITING INSTRUCTIONS:
            1. The post must be fully standalone.
            2. Do not assume prior discussion.
            3. Introduce the context clearly before analysis.
            4. Never start as if continuing an earlier conversation.
            5. Use the "hook" field as the opening line.
            6. Use the anchor-related field (e.g., anchor_focus / problem / decision) to provide context.
            7. Use the relations or supporting fields as reinforcement (bullet points if appropriate).
            8. Use the closing field for reflection or CTA if provided.
            9. Maintain strong readability (short paragraphs, spacing between sections).
            10. Target length: 150–300 words unless the content demands less.
            11. Do not include field names in the output.
            12. Do not output JSON. Output only the final LinkedIn post.
            13. Frame the project as something I built, worked on, or explored.
            14. Use first-person positioning where appropriate.
            15. Do not write like documentation, code review, or architecture audit.
            16. Write like a professional sharing insight with peers.
            
            Example 
            -----------------
            While building a recent project, I noticed a pattern in how I structure systems.
            The entire architecture leans heavily on integrating external APIs and established libraries rather than reinventing core functionality.
            For example:
            The YouTube module interacts directly with the YouTube Data API using the Google API client.
            Video search logic combines OpenAI for generating search terms with YouTube’s API for retrieval.
            Core models integrate tools like Flask-SQLAlchemy, RQ, and even Gravatar.
            The chat module connects to Gemini models via google.generativeai.
            
            Across notebooks, utilities, and application modules, the pattern is consistent:
            build on existing services, orchestrate them well, and focus effort on integration rather than reimplementation.
            
            It reinforced something I’ve come to appreciate:
            
            Leverage the ecosystem.
            Design the glue well.
            Move faster without sacrificing structure.
            
            '''
    def generate_post(self,extracted_data,tone_rules,meta_data,tone):
        os.environ["GOOGLE_API_KEY"] = "..."
        llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
        prompt = ChatPromptTemplate([('system',self.prompt_template),('human','generate')])
        prompter = prompt.invoke({'extracted_data':extracted_data,'tone_writing_rules':tone_rules,'template_metadata':meta_data,'tone':tone})
        
        generated_post = llm.invoke(prompter)
        return generated_post.content



    def image_generator(self,index_to_pick):
        df = pd.read_csv('content_metadata.csv')
        row = df.iloc[index_to_pick]
        if row['extension']=='.ipynb':
            code = f'''{ipynb_to_py(decode(row['content']))}'''
        else:
            code = f'''{decode(row['content'])}'''
        filename = f'{row['filename']}_image.png'
        formatter = ImageFormatter(font_name='DejaVu Sans Mono', line_numbers=True)
        with open(filename, "wb") as f:
            f.write(highlight(code, PythonLexer(), formatter))
        return filename