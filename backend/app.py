import os
import chromadb
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io

from llama_index.core import Settings, VectorStoreIndex, StorageContext, Document
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core.agent.workflow import FunctionAgent

from backend.tools import calculate_speed_fine, mock_toll_wallet_deduction

app = FastAPI(title="Smart Toll AI Agent System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("AIzaSyACPC_LD9qYt64oK6YFcuNrULF2MiO5wvQ")

google_llm = GoogleGenAI(model="gemini-2.5-flash", api_key=API_KEY)
google_embed = GoogleGenAIEmbedding(model="models/text-embedding-004", api_key=API_KEY)

Settings.llm = google_llm
Settings.embed_model = google_embed

os.makedirs("data", exist_ok=True)
law_file_path = os.path.join("data", "traffic_laws.txt")

if os.path.exists(law_file_path):
    with open(law_file_path, "r", encoding="utf-8") as f:
        law_text_content = f.read()
else:
    law_text_content = "No traffic law data available."

db_client = chromadb.PersistentClient(path="./chroma_db_storage")
chroma_collection = db_client.get_or_create_collection("isolated_traffic_laws_v2")
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
storage_context = StorageContext.from_defaults(vector_store=vector_store)

clean_document = Document(text=law_text_content, doc_id="static_smart_city_law_book")

index = VectorStoreIndex.from_documents(
    [clean_document],
    storage_context=storage_context,
    embed_model=google_embed
)

query_engine = index.as_query_engine()

def lookup_traffic_laws(violation_description: str):
    return str(query_engine.query(violation_description))

agent = FunctionAgent(
    name="toll_inspector_agent",
    description="An intelligent traffic enforcement agent that evaluates vehicle logs, checks legal frameworks, and handles fine processing.",
    tools=[lookup_traffic_laws, calculate_speed_fine, mock_toll_wallet_deduction],
    llm=google_llm
)

@app.post("/proces_toll/")
async def process_toll(vechile_id: str, file: UploadFile = File(...)):
    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
        csv_data_string = df.to_string()

        execution_prompt = f"""
        Vehicle ID: {vechile_id}
        Vehicle Log Data:
        {csv_data_string}

        Analyze this vehicle log, check for traffic violations,
        calculate any fines, and process toll deductions.
        """

        agent_response = await agent.run(execution_prompt)
        return {
            "status": "success",
            "vechile_id": vechile_id,
            "report": str(agent_response)
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/")
def read_root():
    return {"status": "online", "message": "Smart City Toll Server API is operating normally"}