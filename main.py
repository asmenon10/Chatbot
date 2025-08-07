import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import chat

# Start the fastapi instance
app = FastAPI(
    title="Qantas RAG Policy Assistant",
    version="1.0.0",
    description="An intelligent assistant for answering Qantas policy questions using RAG.",
)

# do the dumb domain configs, right now most stuff is allowed, think about restricting in the future???
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"],  
)

# Include the chat router
app.include_router(chat.router, prefix="/api", tags=["Chat"])


@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the Qantas RAG Policy Assistant API. Go to /docs for details."}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)