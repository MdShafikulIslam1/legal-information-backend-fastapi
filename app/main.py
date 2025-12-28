
from app.embeddings import make_embeddings
from fastapi import FastAPI, HTTPException,Request
from .settings import GROQ_API_KEY, PINECONE_API_KEY, PINECONE_INDEX_NAME
from langchain_pinecone import PineconeVectorStore
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import logging
from langchain_groq import ChatGroq
from contextlib import asynccontextmanager
from app.utils import get_prompt_template
from fastapi.middleware.cors import CORSMiddleware
from pinecone import Pinecone
from sse_starlette.sse import EventSourceResponse
import asyncio

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for initialized components
embeddings = None
docsearch = None
retriever = None
chat_model = None
rag_chain = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, cleanup on shutdown"""
    global embeddings, docsearch, retriever, chat_model, rag_chain

    logger.info("Initializing chatbot components...")
    try:
        # Check if environment variables are set
        if not GROQ_API_KEY:
            logger.warning("GROQ_API_KEY not set, skipping initialization")
            yield
            return
        
        if not PINECONE_API_KEY:
            logger.warning("PINECONE_API_KEY not set, skipping initialization")
            yield
            return

        # Initialize with timeout
        import asyncio
        
        # Initialize embeddings with timeout
        try:
            embeddings = await asyncio.wait_for(
                asyncio.to_thread(make_embeddings), 
                timeout=30
            )
            logger.info("✓ Embeddings loaded")
        except asyncio.TimeoutError:
            logger.error("Embeddings initialization timed out")
            yield
            return

        # Initialize vector store with timeout
        try:
            docsearch = await asyncio.wait_for(
                asyncio.to_thread(
                    lambda: PineconeVectorStore.from_existing_index(
                        index_name=str(PINECONE_INDEX_NAME),
                        embedding=embeddings
                    )
                ),
                timeout=30
            )
            logger.info("✓ Vector store connected")
        except asyncio.TimeoutError:
            logger.error("Vector store initialization timed out")
            yield
            return

        # Initialize LLM
        chat_model = chat_model = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
        max_tokens=None, 
        timeout=None,
        max_retries=2,
        )

        logger.info("✓ Chat model initialized")

        logger.info("Chatbot initialization complete!")
    except Exception as e:
        logger.error(f"Failed to initialize chatbot: {e}")
        # Don't raise - let the app start anyway
        pass

    yield  # App runs here

    # Cleanup
    logger.info("Shutting down chatbot...")
    embeddings = None
    docsearch = None
    retriever = None
    chat_model = None
    rag_chain = None

# Create FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="Retrieval-Augmented Generation Chatbot",
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan
)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Legal information Chatbot API is running ✅"}

@app.get("/health-check")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "components": {
            "embeddings": embeddings is not None,
            "docsearch": docsearch is not None,
            "chat_model": chat_model is not None
        }
    }

@app.post("/practice")
async def practice_endpoint(request: Request):
    req = await request.json()  # Expect {"text": "your query here"}

    # Convert text to vector
    embeddings = make_embeddings()
    query_vector = embeddings.embed_query(req["query"])

    # Pinecone search
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(str(PINECONE_INDEX_NAME))
    stats = index.describe_index_stats()
    retriever = docsearch.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": 5,
        }
    )
    
    docs = retriever.invoke(req["query"])
    
    results = [
        {
            "content": doc.page_content,
            "metadata": doc.metadata
        }
        for doc in docs
    ]

    return {"results": results}


@app.get("/namespaces")
async def list_namespaces():
    """List available namespaces in the index"""
    try:
        pc = Pinecone(api_key=PINECONE_API_KEY)
        index = pc.Index(str(PINECONE_INDEX_NAME))
        stats = index.describe_index_stats()

        namespaces = [
            {
                "name": ns,
                "vector_count": info.get("vector_count", 0)
            }
            for ns, info in stats.namespaces.items()
        ]

        return {"namespaces": namespaces}
    except Exception as e:
        logger.error(f"Error fetching namespaces: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def create_dynamic_retriever(top_k: int):
    """Create retriever with dynamic parameters"""
    return docsearch.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": top_k,
            # "namespace": namespace
        }
    )


def create_rag_chain_dynamic(top_k: int):
    """Create dynamic RAG chain"""
    global chat_model
    retriever = create_dynamic_retriever(top_k)
    
    # Create the prompt template
    prompt = get_prompt_template()
    
    # Create a simple RAG chain
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)
    
    rag_chain = (
        {"context": retriever | format_docs, "input": RunnablePassthrough()}
        | prompt
        | chat_model
        | StrOutputParser()
    )
    
    return rag_chain


async def generate_chatbot_reply(user_msg: str) -> str:
    """
    Generate chatbot response from your RAG pipeline.
    """
    try:
        # Use a default namespace and top_k (you can make this dynamic later)
        namespace = "support-information"
        top_k = 3

        chain = create_rag_chain_dynamic(namespace, top_k)

        # Use async thread so it doesn’t block FastAPI event loop
        response = await asyncio.to_thread(chain.invoke, user_msg)

        # Add friendly tone or greeting
        reply = f"👋 Hi there! {response.strip()}"
        return reply

    except Exception as e:
        logger.error(f"Chatbot generation failed: {e}")
        return "Sorry, I'm having trouble understanding that. Please try again."



# -------------------------------------------------
# 🧩 SSE Streaming endpoint (GET request)
@app.get("/chatbot/stream")
async def stream_chat(request: Request, query: str):
    """
    Stream chatbot responses as SSE events.
    Example: /chatbot/stream?msg=hello&namespace=support-info&top_k=3
    """
    print("Streaming query:", query)
    chain = create_rag_chain_dynamic(5)
    result = chain.invoke(query)

    async def event_generator():
        try:
            async for chunk in chain.astream(query):
                if await request.is_disconnected():
                    print("Client disconnected")
                    break
                # Send incremental chunk
                yield {"event": "message", "data": chunk}
                await asyncio.sleep(0.05)
        except Exception as e:
            yield {"event": "error", "data": str(e)}
        finally:
            yield {"event": "message", "data": "[DONE]"}

    return EventSourceResponse(event_generator())




# @app.post("/chatbot/stream")
# async def stream_chat(request: Request, chat_request: ChatRequest):
#     """
#     SSE Streaming Chatbot Endpoint
#     """
#     try:
#         logger.info(f"Streaming query: {chat_request.msg[:50]}...")

#         chain = create_rag_chain_dynamic(chat_request.namespace, chat_request.top_k)

#         # Async generator for streaming tokens
#         async def event_generator():
#             loop = asyncio.get_event_loop()

#             # callback handler to stream chunks from LangChain
#             async for chunk in chain.astream(chat_request.msg):
#                 # Each chunk is text — stream to client as SSE
#                 if await request.is_disconnected():
#                     logger.info("Client disconnected.")
#                     break

#                 yield {"event": "token", "data": chunk}

#             # When done, you can add a done signal
#             yield {"event": "done", "data": "[DONE]"}

#         return EventSourceResponse(event_generator())

#     except Exception as e:
#         logger.error(f"Streaming error: {e}")
#         raise HTTPException(status_code=500, detail=str(e))



# @app.post("/chatbot")
# async def chat(request: ChatRequest):
#     print("hit",request.json())
#     """
#     Main chatbot endpoint with RAG

#     - **msg**: User's question
#     - **namespace**: Pinecone namespace
#     - **top_k**: Documents to retrieve
#     """
#     try:
#         import time
#         start_time = time.time()

#         logger.info(f"Processing query: {request["query"][:50]}...")

#         # For simple response, sources need to be retrieved separately
#         chain = create_rag_chain_dynamic(5)
#         docs = chain.invoke(request.query)
        
#         sources = [
#             {
#                 "content": doc.page_content[:200],
#                 "metadata": doc.metadata
#             }
#             for doc in docs[:3]
#         ]

#         logger.info(f"Response generated in {retrieval_time:.2f}ms")

#         return ChatResponse(
#             answer=response,
#             sources=sources,
#             retrieval_time_ms=round(retrieval_time, 2)
#         )

#     except Exception as e:
#         logger.error(f"Error processing chat: {str(e)}")
#         raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
