from fastapi import APIRouter
from schemas import UserQuery, BotResponse
from services.rag_service import rag_system
from utils import detect_policy_query, get_action_buttons_for_query

router = APIRouter()

@router.post("/query", response_model=BotResponse)
def handle_query(payload: UserQuery):
    """handles user query adn guides appropriately"""
    try:
        if not payload.user_input:
             return BotResponse(reply="Please provide a question or topic!")

        if len(payload.history) == 0:
            welcome = "G'day! 👋 I'm Roo, your Qantas policy assistant. I can help with cancellations, refunds, baggage, and more. What would you like to know?"
            return BotResponse(reply=welcome)

        user_input = payload.user_input.strip()

        if user_input.lower() in ["hello", "hi", "hey", "g'day"]:
            return BotResponse(
                reply="Hello! I'm Roo, your Qantas policy assistant! 🦘 How can I help you today?"
            )

        action_buttons = get_action_buttons_for_query(user_input)

        if detect_policy_query(user_input):
            answer = rag_system.answer_question(user_input)
            return BotResponse(
                reply=answer,
                action_buttons=action_buttons if action_buttons else None,
            )
        else:
            general_response = f"I see you're asking about '{user_input}'. My expertise is in Qantas policies like baggage, cancellations, and refunds. How can I assist you with those topics? 🛫"
            return BotResponse(
                reply=general_response,
                action_buttons=action_buttons if action_buttons else None,
            )

    except Exception as e:
        print(f"Error in /query endpoint: {e}")
        return BotResponse(reply="I'm having a moment! 😅 Could you please rephrase that? I'm here to help with Qantas policy questions.")

@router.get("/health", summary="Check API Health")
def health_check():
    """Check this endpoint using postman bro"""
    return {"status": "healthy", "message": "Qantas RAG Module is running."}
