from typing import List
from schemas import ActionButton 

ACTION_PROPOSALS = {
    "change": {
        "text": "Change My Flight",
        "action_id": "changeFlights",
        "description": "Modify your existing booking",
        "keywords": ["change", "modify", "reschedule", "alter", "update", "rebook"],
    },
    "cancel": {
        "text": "Cancel My Flight",
        "action_id": "idAqireTransform",
        "description": "Cancel your current booking",
        "keywords": ["cancel", "refund", "remove", "delete", "terminate"],
    },
    "baggage": {
        "text": "Check Baggage Info",
        "action_id": "goToBaggageInformation",
        "description": "View baggage allowance details",
        "keywords": ["bag", "luggage", "baggage", "carry-on", "suitcase", "weight"],
    },
    "dietary": {
        "text": "Special Meal Request",
        "action_id": "gotoSpecialRequests",
        "description": "Request dietary accommodations",
        "keywords": ["meal", "food", "diet", "dietary", "vegetarian", "vegan"],
    },
    "sports": {
        "text": "Sporting Equipment",
        "action_id": "gotoSpecialRequests",
        "description": "Request for carrying sporting equipment",
        "keywords": ["sport", "sporting", "equipment", "sports", "bike", "golf", "ski"],
    },
}

def detect_policy_query(user_input: str) -> bool:
    """Detects if a user's query is about policies that should use the RAG system."""
    policy_keywords = [
        "pnr", "cancel", "cancellation", "policy", "refund", "rebook", "rebooking",
        "baggage", "upgrade", "cabin", "price", "breakdown", "dangerous goods",
        "restrictions", "fees", "charges", "rules", "till when", "how long",
        "time limit", "deadline", "what is", "how much", "how many", "allowance",
        "weight", "size", "cost", "fare", "ticket", "booking", "flight", "travel",
    ]
    text = user_input.lower()
    return any(keyword in text for keyword in policy_keywords)

def get_action_buttons_for_query(user_input: str) -> List[ActionButton]:
    """Returns a list of relevant action buttons based on keywords in the user query."""
    text = user_input.lower()
    buttons = []
    for proposal in ACTION_PROPOSALS.values():
        if any(keyword in text for keyword in proposal["keywords"]):
            buttons.append(
                ActionButton(
                    text=proposal["text"],
                    action_id=proposal["action_id"],
                    description=proposal["description"],
                )
            )
    return buttons