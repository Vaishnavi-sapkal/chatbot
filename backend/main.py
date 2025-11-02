from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Language Agnostic Chatbot Backend running!"}
