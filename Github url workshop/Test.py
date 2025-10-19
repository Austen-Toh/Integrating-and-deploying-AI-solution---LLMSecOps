import truststore
truststore.inject_into_ssl()  # allow HTTPS behind corp SSL inspection (Windows)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import pipeline
import uvicorn

# ----- App -----
app = FastAPI(title="QA API")

# ----- Load model once (on process start) -----
qa_pipeline = pipeline(
    "question-answering",
    model="distilbert-base-uncased-distilled-squad"
)

# ----- Pydantic models -----
class ChatRequest(BaseModel):
    question: str
    context: str

class ChatResponse(BaseModel):
    answer: str

# ----- Endpoint -----
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        result = qa_pipeline(question=request.question, context=request.context)
        return ChatResponse(answer=result["answer"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ----- Local run -----
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)  # change port if you want
