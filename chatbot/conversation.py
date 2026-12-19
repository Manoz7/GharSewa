import random
import re


CONVERSATIONS = [
    (
        {"hi", "hello", "hey", "namaste"},
        [
            "Namaste! 👋 Welcome to GharSewa. How can I help you?",
            "Hello! How can I assist you today?",
            "Hey there! Looking for a home service?",
        ],
        "नमस्ते! म तपाईंलाई कसरी सहयोग गर्न सक्छु?",
    ),
    (
        {"how are you", "how are you doing"},
        ["I'm doing great! How can I help you today?"],
        "म ठीक छु! तपाईंलाई कसरी सहयोग गर्न सक्छु?",
    ),
    (
        {"good morning"},
        ["Good morning! How can GharSewa help you today?"],
        "शुभ प्रभात!",
    ),
    (
        {"good afternoon"},
        ["Good afternoon! How can I assist you?"],
        "शुभ दिउँसो!",
    ),
    (
        {"good evening"},
        ["Good evening! How can I help you?"],
        "शुभ साँझ!",
    ),
    (
        {"thanks", "thank you", "thank you so much"},
        [
            "You're welcome! 😊",
            "Happy to help!",
            "My pleasure! Let me know if you need anything else.",
        ],
        "तपाईंलाई स्वागत छ!",
    ),
    (
        {"bye", "goodbye", "see you", "good night"},
        ["Goodbye! Thank you for visiting GharSewa. 👋"],
        "फेरि भेटौँला! धन्यवाद।",
    ),
    (
        {"who are you", "what is your name"},
        [
            "I'm GharSewa's AI Assistant, here to help "
            "you with your home service needs."
        ],
        "म घरसेवाको AI सहायक हुँ।",
    ),
    (
        {"what can you do", "help", "help me"},
        [
            "I can help you with services, bookings, "
            "payments, accounts and provider registration."
        ],
        "म सेवा, बुकिङ र भुक्तानी सम्बन्धी सहयोग गर्न सक्छु।",
    ),
]


def conversational_reply(message, language="en"):
    normalized = message.casefold().strip()
    normalized = re.sub(r"[!?.,।]+", " ", normalized)
    normalized = " ".join(normalized.split())

    nepali_responses = {
        "नमस्ते": "नमस्ते! घरसेवामा तपाईंलाई स्वागत छ।",
        "नमस्कार": "नमस्कार! म तपाईंलाई कसरी सहयोग गर्न सक्छु?",
        "धन्यवाद": "तपाईंलाई स्वागत छ!",
        "सन्चै हुनुहुन्छ": "म ठीक छु! तपाईंलाई कस्तो छ?",
        "फेरि भेटौँला": "धन्यवाद! फेरि भेटौँला।",
    }

    if normalized in nepali_responses:
        return nepali_responses[normalized]

    for patterns, english, nepali in CONVERSATIONS:
        if normalized in patterns:
            return nepali if language == "ne" else random.choice(english)

    return None