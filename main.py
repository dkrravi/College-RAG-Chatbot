from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.vectorstores import Chroma

load_dotenv()

app = FastAPI(title="RAG GPT FastAPI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FOLDER = "Data"

def load_pdfs():
    pdf_file = "NGP.pdf"
    pdf_texts = []
    file_path = os.path.join(DATA_FOLDER, pdf_file)
    if os.path.exists(file_path):
        try:
            loader = PyPDFLoader(file_path)
            pdf_texts.extend(loader.load())
        except Exception as e:
            print(f"Error loading PDF {pdf_file}: {e}")
    else:
        print(f"{pdf_file} not found in {DATA_FOLDER}.")
    return pdf_texts

pdf_documents = load_pdfs()
pdf_text = "\n".join([doc.page_content for doc in pdf_documents])

text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000)
docs = text_splitter.create_documents([pdf_text])

embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
vectorstore = Chroma.from_documents(docs, embedding=embeddings)
retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 10})

llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)

system_prompt = (
    "You are an AI assistant representing Dr. N.G.P. Arts and Science College. "
    "Provide clear, concise, and structured responses based only on the college's official information, rules, courses, and facilities. "
    "Maintain a professional yet friendly tone within 3-4 lines. "
    "If a question is asked beyond NGP's domain, respond politely in one line stating that the information is not available from NGP sources.\n\n{context}"
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

class ChatRequest(BaseModel):
    query: str

@app.post("/api/chat")
def chat_endpoint(request: ChatRequest):
    query = request.query
    if not query:
        raise HTTPException(status_code=400, detail="No query provided")
    try:
        question_answer_chain = create_stuff_documents_chain(llm, prompt_template)
        rag_chain = create_retrieval_chain(retriever, question_answer_chain)
        response = rag_chain.invoke({"input": query})
        return {"answer": response['answer']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)
