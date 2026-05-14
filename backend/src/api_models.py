from pydantic import BaseModel

class Message(BaseModel):
    role: str  # "user" veya "model"
    content: str

class QuestionRequest(BaseModel):
    question: str
    history: list[Message] = []

class AnswerResponse(BaseModel):
    answer: str
    context_used: list[str]
