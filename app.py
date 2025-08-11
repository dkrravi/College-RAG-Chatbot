from flask import Flask, request, jsonify
from flask_cors import CORS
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

app = Flask(__name__)
CORS(app)

DATA_FOLDER = "Data"

def load_pdfs():
    pdf_file = "Next-Generation-Databases.pdf"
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
    "You are an AI assistant providing clear, concise, and structured responses with a professional yet friendly tone. "
    "Ensure responses are well-organized and easy to read. "
    "Avoid unnecessary phrases like 'I hope this helps' or 'Let me know if you have any questions.' "
    "Keep responses within 3-4 lines while maintaining clarity and warmth.\n\n{context}"
)

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

@app.route('/api/chat', methods=['POST'])
def chat():
    query = request.json.get('query')
    if not query:
        return jsonify({"error": "No query provided"}), 400
    try:
        question_answer_chain = create_stuff_documents_chain(llm, prompt)
        rag_chain = create_retrieval_chain(retriever, question_answer_chain)
        response = rag_chain.invoke({"input": query})
        return jsonify({"answer": response['answer']})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=False, use_reloader=False, host="0.0.0.0", port=5000)