"""
Module 11 — RAG (Retrieval-Augmented Generation) in 30 lines.

What we're teaching:
  - RAG = "give the AI a cheat sheet before it answers."
  - Three steps: (1) embed your docs (2) store them (3) retrieve top-K and stuff into the prompt.
  - We use Chroma (in-memory) so there's no DB setup.

Run:
    python day2_advanced/11_rag_basics.py
"""

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from dotenv import load_dotenv

load_dotenv()


# --- Step 1: our "knowledge base" (pretend this is your company's docs) ---
docs = [
    Document(page_content="The Prompt-to-Protocol bootcamp is 2 days long, 6 hours per day."),
    Document(page_content="Day 1 covers LLMs, prompts, memory, structured output, and tools."),
    Document(page_content="Day 2 covers LangChain, LangGraph, RAG, memory persistence, and MCP."),
    Document(page_content="The capstone is a GPT-4o chatbot with custom tools and an MCP server."),
    Document(page_content="Attendees need Python 3.11+, an OpenAI API key, and VS Code."),
    Document(page_content="No GPU is required. Everything runs on an API key and a laptop."),
    Document(page_content="The no-code track uses n8n, which has a native AI Agent node."),
]


# --- Step 2: embed and store in Chroma (in-memory vector DB) ---
vectorstore = Chroma.from_documents(docs, embedding=OpenAIEmbeddings())
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})   # top 3 most similar


# --- Step 3: the "stuff the docs into the prompt" chain ---
prompt = ChatPromptTemplate.from_template(
    "Answer the question using only the context below.\n"
    "If the answer isn't in the context, say you don't know.\n\n"
    "Context:\n{context}\n\n"
    "Question: {input}"
)

llm = ChatOpenAI(model="gpt-4o", temperature=0)
doc_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(retriever, doc_chain)


# --- Ask questions ---
questions = [
    "How long is the bootcamp?",
    "Do I need a GPU?",
    "What's the no-code tool?",
    "Is there a lunch break?",   # not in docs — should say "I don't know"
]

for q in questions:
    print(f"\nQ: {q}")
    result = rag_chain.invoke({"input": q})
    print(f"A: {result['answer']}")
    print(f"   (retrieved {len(result['context'])} chunks)")
