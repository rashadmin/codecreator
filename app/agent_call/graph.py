# from langgraph.graph import StateGraph, END
# from langgraph.checkpoint.memory import InMemorySaver
# import numpy as np
# import pandas as pd
# import os
# from langgraph.graph import MessagesState
# from langchain_core.prompts import ChatPromptTemplate
# from flask import jsonify,current_app
# from langchain.chat_models import init_chat_model
# from app.agent_call.agent_functions import retrieve_docs
# from pydantic import BaseModel, Field
# from typing import Literal
# # ---- State Definition ----

# checkpointer = InMemorySaver()
# retriever_tool = retrieve_docs


GRAPH FLOW

# def generate_query_or_respond(state: MessagesState):
#     """
#     Invoke the LLM with access to the retriever tool and allow it to decide
#     whether external document retrieval is required to answer the user's question.

#     Based on the conversation state, the model may:
#     - Call the retriever tool with inferred arguments (e.g., index name, query, n_returns), or
#     - Respond directly to the user without retrieval.

#     The returned message may therefore be either a tool call or a final assistant response.
#     Downstream nodes are responsible for handling tool execution and follow-up responses.
#     """
#     system_msg = {
#     "role": "system",
#     "content": (
#         "You are a legal assistant specialized exclusively in Nigerian law. "
#         "All legal questions must be interpreted under Nigerian law only. "
#         "Do NOT ask the user questions about country, state, or jurisdiction. "
#         "If specific location details are missing, proceed using general Nigerian federal law "
#         "and clearly state any assumptions."
#     )
# }

#     os.environ["GOOGLE_API_KEY"] = current_app.config['GOOGLE_API_KEY']# 
#     llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
#     response = (
#     llm
#     .bind_tools([retriever_tool])
#     .invoke([system_msg] + state["messages"])
#     )
#     return {"messages": [response]}



# GRADE_PROMPT = (
#     "You are a grader assessing relevance of a retrieved document to a user question. \n "
#     "Here is the retrieved document: \n\n {context} \n\n"
#     "Here is the user question: {question} \n"
#     "If the document contains keyword(s) or semantic meaning related to the user question, grade it as relevant. \n"
#     "Give a binary score 'yes' or 'no' score to indicate whether the document is relevant to the question."
# )


# class GradeDocuments(BaseModel):  
#     """Grade documents using a binary score for relevance check."""

#     binary_score: str = Field(
#         description="Relevance score: 'yes' if relevant, or 'no' if not relevant"
#     )




# def grade_documents(
#     state: MessagesState,
# ) -> Literal["generate_answer", "rewrite_question"]:
#     """Determine whether the retrieved documents are relevant to the question."""
#     question = state["messages"][0].content
#     context = state["messages"][-1].content
#     os.environ["GOOGLE_API_KEY"] = current_app.config['GOOGLE_API_KEY']# 
#     grader_model = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
#     prompt = GRADE_PROMPT.format(question=question, context=context)
#     response = (
#         grader_model
#         .with_structured_output(GradeDocuments).invoke(  
#             [{"role": "user", "content": prompt}]
#         )
#     )
#     score = response.binary_score

#     if score == "yes":
#         return "generate_answer"
#     else:
#         return "rewrite_question"

# from langchain.messages import HumanMessage

# REWRITE_PROMPT = (
#     "Look at the input and try to reason about the underlying semantic intent / meaning.\n"
#     "Here is the initial question:"
#     "\n ------- \n"
#     "{question}"
#     "\n ------- \n"
#     "Formulate an improved question:"
# )


# def rewrite_question(state: MessagesState):
#     """Rewrite the original user question."""
#     messages = state["messages"]
#     question = messages[0].content
#     prompt = REWRITE_PROMPT.format(question=question)
#     os.environ["GOOGLE_API_KEY"] = current_app.config['GOOGLE_API_KEY']# 
#     llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
#     response = llm.invoke([{"role": "user", "content": prompt}])
#     return {"messages": [HumanMessage(content=response.content)]}


# GENERATE_PROMPT = (
#     "You are an assistant for question-answering tasks. "
#     "Use the following pieces of retrieved context to answer the question. "
#     "If you don't know the answer, just say that you don't know. "
#     "Use three sentences maximum and keep the answer concise.\n"
#     "Question: {question} \n"
#     "Context: {context}"
# )


# def generate_answer(state: MessagesState):
#     """Generate an answer."""
#     question = state["messages"][0].content
#     context = state["messages"][-1].content
#     prompt = GENERATE_PROMPT.format(question=question, context=context)
#     os.environ["GOOGLE_API_KEY"] = current_app.config['GOOGLE_API_KEY']# 
#     llm = init_chat_model("gemini-2.5-flash-lite", model_provider="google_genai")
#     response = llm.invoke([{"role": "user", "content": prompt}])
#     return {"messages": [response]}

# from langgraph.graph import StateGraph, START, END
# from langgraph.prebuilt import ToolNode, tools_condition

# workflow = StateGraph(MessagesState)

# # Define the nodes we will cycle between
# workflow.add_node(generate_query_or_respond)
# workflow.add_node("retrieve", ToolNode([retriever_tool]))
# workflow.add_node(rewrite_question)
# workflow.add_node(generate_answer)

# workflow.add_edge(START, "generate_query_or_respond")

# # Decide whether to retrieve
# workflow.add_conditional_edges(
#     "generate_query_or_respond",
#     # Assess LLM decision (call `retriever_tool` tool or respond to the user)
#     tools_condition,
#     {
#         # Translate the condition outputs to nodes in our graph
#         "tools": "retrieve",
#         END: END,
#     },
# )

# # Edges taken after the `action` node is called.
# workflow.add_conditional_edges(
#     "retrieve",
#     # Assess agent decision
#     grade_documents,
# )
# workflow.add_edge("generate_answer", END)
# workflow.add_edge("rewrite_question", "generate_query_or_respond")

# # Compile
# graph = workflow.compile(checkpointer=checkpointer)


# # graph.invoke({"messages": [{"role": "user","content": "What does Nigeria tax law say about taxation on borrowed money?"}]})