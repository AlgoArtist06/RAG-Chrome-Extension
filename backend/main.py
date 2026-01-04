import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace, HuggingFaceEmbeddings
from langchain_community.document_loaders import YoutubeLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser

# Initialize App
app = FastAPI()

# Enable CORS for Chrome Extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State (Ideally use a persistent store or session-based storage)
state = {
    "vector_store": None,
    "retriever": None,
    "rag_chain": None
}

# --- Models ---
class InitRequest(BaseModel):
    video_url: str

class ChatRequest(BaseModel):
    question: str

# --- Components Initialization ---
# Ensure Token is set
if "HUGGINGFACEHUB_API_TOKEN" not in os.environ:
    # Fallback to hardcoded for demo purposes if environment variable is missing
    # In production, use .env files
    # Fallback/Warning if not set
    # os.environ["HUGGINGFACEHUB_API_TOKEN"] = "hf_..."
    print("Warning: HUGGINGFACEHUB_API_TOKEN not found in environment variables.")

# Initialize LLM
repo_id = "meta-llama/Llama-3.3-70B-Instruct"
llm = HuggingFaceEndpoint(
    repo_id=repo_id,
    task="text-generation",
    max_new_tokens=512,
    do_sample=False,
    repetition_penalty=1.03,
)
chat_model = ChatHuggingFace(llm=llm)

# Initialize Embeddings
embedding_model = HuggingFaceEmbeddings(model_name="BAAI/bge-large-en-v1.5")


# --- Helper Functions ---
def format_docs(retrieved_docs):
    return "\n\n".join(doc.page_content for doc in retrieved_docs)

# --- Endpoints ---

@app.post("/init")
async def initialize_video(request: InitRequest):
    try:
        # Extract ID
        if "v=" in request.video_url:
            video_id = request.video_url.split("v=")[1].split("&")[0]
        elif "youtu.be" in request.video_url:
            video_id = request.video_url.split("/")[-1]
        else:
            # Fallback direct ID assumption
            video_id = request.video_url

        print(f"Loading video: {video_id}")
        
        # 1. Load Transcript
        loader = YoutubeLoader(video_id=video_id, language=["en", "hi"])
        docs = loader.load()
        transcript = docs[0].page_content
        
        # 2. Split
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = splitter.create_documents([transcript])
        
        # 3. Index
        state["vector_store"] = FAISS.from_documents(chunks, embedding_model)
        state["retriever"] = state["vector_store"].as_retriever(search_type="similarity", search_kwargs={"k": 4})
        
        # 4. Build Chain
        
        # Prompts
        query_rewrite_prompt = PromptTemplate(
            template="""
            You are a semantic query understanding engine.
            Rewrite the user's query into a single, clean, context-rich plain-text description 
            that captures the true intent for semantic search.
            
            Rules:
            - If the query is in Hindi, TRANSLATE it to English.
            - Output ONE natural-language English sentence only.
            - Do NOT answer the query.
            - Do NOT add JSON.
            
            User Query: "{user_query}"
            """,
            input_variables=['user_query']
        )
        
        rag_prompt = PromptTemplate(
            template="""
            You are a smart assistant. 
            Answer the question based ONLY on the provided transcript context.
            
            ### Formatting Guidelines:
            - Use **Markdown** formatting.
            - Start with a clear **Header** (e.g., ### Summary).
            - Use **Bullet Points** for key details.
            - Highlight important terms in **Bold**.
            - Keep paragraphs short and readable.

            ### Language Rules:
            - If user asks in Hindi, answer in Hindi (but keep the Markdown structure).
            - If user asks in English, answer in English.
            
            Context:
            {context}
            
            Question: {question}
            """,
            input_variables=['context', 'question']
        )
        
        parser = StrOutputParser()
        
        retrieval_chain = (
            RunnablePassthrough() 
            | query_rewrite_prompt 
            | chat_model 
            | parser 
            | state["retriever"] 
            | RunnableLambda(format_docs)
        )
        
        state["rag_chain"] = (
            RunnableParallel({
                'context': retrieval_chain,
                'question': RunnablePassthrough()
            })
            | rag_prompt
            | chat_model
            | parser
        )
        
        return {"status": "success", "message": "Video indexed successfully"}
        
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    if not state["rag_chain"]:
        raise HTTPException(status_code=400, detail="No video initialized. Call /init first.")
    
    try:
        response = state["rag_chain"].invoke(request.question)
        return {"answer": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
