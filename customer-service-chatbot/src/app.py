from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import re

app = Flask(__name__)
CORS(app)

# Knowledge Base with e-commerce specific responses
knowledge_base = [
    {
        "patterns": ["hi", "hello", "hey", "good morning", "good evening"],
        "responses": [
            "Hello! Welcome to our Customer Support. How can I help you today?",
            "Hi there! How can I assist you with your order or account?"
        ],
        "tags": ["greeting"]
    },
    {
        "patterns": ["bye", "goodbye", "see you", "quit", "exit", "thank you", "thanks"],
        "responses": [
            "Goodbye! Have a great day. Feel free to reach out if you need further assistance.",
            "You're welcome! Have a wonderful day.",
            "See you later! Don't hesitate to contact us again."
        ],
        "tags": ["farewell"]
    },
    {
        "patterns": ["refund", "return", "money back", "refund policy", "return policy", "get a refund"],
        "responses": [
            "You can request a refund within 30 days of delivery. Please share your order number and reason for return.",
            "Our refund policy allows returns within 30 days. What's your order number?",
            "I can help with your refund. Could you provide your order details?"
        ],
        "tags": ["refund"]
    },
    {
        "patterns": ["track", "tracking", "where is my order", "delivery status", "track order", "shipment status"],
        "responses": [
            "You can track your order using the tracking link sent to your email. If you share your order number, I can help look it up.",
            "Please provide your order number so I can check the status for you.",
            "Tracking information is available in your order confirmation email."
        ],
        "tags": ["tracking"]
    },
    {
        "patterns": ["shipping", "delivery time", "how long", "ship", "shipping time", "delivery estimate"],
        "responses": [
            "Standard shipping usually takes 3-5 business days. Express shipping takes 1-2 business days.",
            "Shipping times vary by location. Where are you ordering from/to?",
            "Most orders ship within 1 business day and arrive in 3-5 days."
        ],
        "tags": ["shipping"]
    },
    {
        "patterns": ["cancel", "cancel order", "stop order", "order cancellation"],
        "responses": [
            "Orders can be canceled within 1 hour of placement. Please provide your order number.",
            "I can cancel your order if it hasn't shipped yet. What's your order number?",
            "For order cancellation, share your order details with me."
        ],
        "tags": ["cancel"]
    },
    {
        "patterns": ["payment failed", "card declined", "payment issue", "payment error"],
        "responses": [
            "Please confirm your billing details and try again. If it still fails, try another payment method or contact your bank.",
            "Payment issues can often be resolved by updating your payment information. Would you like help?",
            "I see you had a payment problem. Would you like to try another payment method?"
        ],
        "tags": ["payment"]
    },
    {
        "patterns": ["support", "help", "contact", "agent", "human", "representative"],
        "responses": [
            "I can connect you to a human agent. Please provide your email and order number.",
            "For immediate assistance, I can transfer you to our support team. What's your order number?",
            "You can reach our support team at support@example.com or call us at 1-800-123-4567."
        ],
        "tags": ["support"]
    },
    {
        "patterns": ["missing item", "item missing", "incomplete order", "part of order missing"],
        "responses": [
            "Sorry about that. Please share your order number and the missing item(s) so we can fix it quickly.",
            "I'll report the missing item. Could you provide your order details?",
            "We'll resolve this immediately. What's your order number?"
        ],
        "tags": ["missing"]
    },
    {
        "patterns": ["wrong item", "incorrect item", "received wrong item"],
        "responses": [
            "I'm sorry you received the wrong item. Please share your order number and a photo of what you received.",
            "We'll arrange an exchange. Could you provide your order details?",
            "That's not right. Please send me your order number and I'll fix this."
        ],
        "tags": ["wrong"]
    },
    {
        "patterns": ["damaged", "broken", "defective", "arrived damaged"],
        "responses": [
            "I'm sorry your item arrived damaged. Please send your order number and a photo of the damage.",
            "We'll process a replacement. Could you provide your order details?",
            "That shouldn't have happened. Please share your order number."
        ],
        "tags": ["damaged"]
    },
    {
        "patterns": ["warranty", "warranty policy", "repair", "replacement under warranty"],
        "responses": [
            "Warranty coverage depends on the product. Please share your order number and product name.",
            "Our warranty policy covers manufacturing defects. What product are you referring to?",
            "I can check your warranty status. Could you provide your order details?"
        ],
        "tags": ["warranty"]
    },
    {
        "patterns": ["exchange", "swap", "replace", "replacement"],
        "responses": [
            "Exchanges are available within 30 days of delivery. Please share your order number and the item you want.",
            "We can arrange an exchange. What's your order number?",
            "I'll process the exchange for you. Could you provide your order details?"
        ],
        "tags": ["exchange"]
    },
    {
        "patterns": ["size issue", "wrong size", "need different size"],
        "responses": [
            "No problem. We can exchange sizes within 30 days. Please provide your order number and desired size.",
            "Size exchanges are easy. What size would you like?",
            "I'll arrange the size exchange. Could you share your order number?"
        ],
        "tags": ["size"]
    },
    {
        "patterns": ["promo code", "discount code", "coupon", "voucher"],
        "responses": [
            "Promo codes can be applied at checkout. Please share the code and any error you see.",
            "I can check if that promo code is valid. What's the code?",
            "Promo codes are entered during checkout. Did you see an error?"
        ],
        "tags": ["promo"]
    },
    {
        "patterns": ["price match", "price matching", "cheaper elsewhere"],
        "responses": [
            "We do offer price matching in some cases. Please share the competitor link and your order number if applicable.",
            "I can check if we can match that price. What's the competitor's website?",
            "Our price matching policy applies to qualifying items. Could you provide details?"
        ],
        "tags": ["price"]
    },
    {
        "patterns": ["invoice", "receipt", "billing receipt"],
        "responses": [
            "I can help with an invoice or receipt. Please share your order number and email.",
            "Your digital receipt is in your order confirmation email. Need a physical copy?",
            "I can resend your receipt. What email address should I use?"
        ],
        "tags": ["invoice"]
    },
    {
        "patterns": ["chargeback", "dispute", "unauthorized charge"],
        "responses": [
            "I'm sorry to hear that. Please share your order details so we can investigate and resolve this.",
            "We'll look into this immediately. Could you provide your order number?",
            "Chargebacks require verification. Please share your order details with me."
        ],
        "tags": ["chargeback"]
    },
    {
        "patterns": ["account", "login", "sign in", "password reset", "forgot password"],
        "responses": [
            "You can reset your password using the 'Forgot Password' link on the login page. If that doesn't work, share your email.",
            "Password resets are available on our login page. Need help finding it?",
            "I can help with account issues. What's your email address?"
        ],
        "tags": ["account"]
    },
    {
        "patterns": ["change email", "update email", "wrong email"],
        "responses": [
            "We can update your email address. Please share your order number and the correct email.",
            "Email updates require verification. What's your current email?",
            "I'll update your email. Could you provide your order details?"
        ],
        "tags": ["email"]
    },
    {
        "patterns": ["subscription", "cancel subscription", "pause subscription"],
        "responses": [
            "Subscriptions can be managed in your account settings. If you want me to help, please share your account email.",
            "I can help cancel your subscription. What's your account email?",
            "Subscription management is in your account dashboard. Need assistance?"
        ],
        "tags": ["subscription"]
    },
    {
        "patterns": ["billing", "billing issue", "invoice issue"],
        "responses": [
            "Please share your order number and describe the billing issue so I can help.",
            "Billing issues can often be resolved quickly. What's your order number?",
            "I'll review your billing. Could you provide your order details?"
        ],
        "tags": ["billing"]
    },
    {
        "patterns": ["out of stock", "restock", "when available"],
        "responses": [
            "I can check restock timing. Please share the product name or link.",
            "We'll notify you when this item is back in stock. What's your email?",
            "That item is temporarily unavailable. Would you like to be notified?"
        ],
        "tags": ["stock"]
    },
    {
        "patterns": ["order confirmation", "didn't receive confirmation", "no confirmation email"],
        "responses": [
            "Sometimes confirmation emails land in spam. If you share your email, I can check and resend it.",
            "I can resend your order confirmation. What email address should I use?",
            "Order confirmations are sent immediately. Did you check spam?"
        ],
        "tags": ["confirmation"]
    },
    {
        "patterns": ["gift", "gift order", "gift wrap", "gift message"],
        "responses": [
            "We offer gift options on eligible items. Please share your order number or the product link.",
            "Gift wrapping is available at checkout. Need help with that?",
            "I can add a gift message. What's your order number?"
        ],
        "tags": ["gift"]
    },
    {
        "patterns": ["international shipping", "ship internationally", "overseas delivery"],
        "responses": [
            "Yes, we ship internationally to many countries. Please share your location for availability and rates.",
            "International shipping is available. Where are you shipping to?",
            "We ship worldwide. What's your destination country?"
        ],
        "tags": ["international"]
    },
    {
        "patterns": ["tax", "sales tax", "vat", "customs"],
        "responses": [
            "Taxes depend on your location and local regulations. Please share your country/state.",
            "We collect applicable taxes at checkout. Need clarification?",
            "Tax policies vary by region. What's your shipping location?"
        ],
        "tags": ["tax"]
    },
    {
        "patterns": ["address verification", "invalid address", "address error"],
        "responses": [
            "Please provide your full address and ZIP/postal code so I can verify it.",
            "Address issues can be corrected in your account settings. Need help?",
            "I'll verify your address. Could you provide your order details?"
        ],
        "tags": ["address"]
    },
    {
        "patterns": ["return label", "return shipping label"],
        "responses": [
            "I can email you a return label. Please provide your order number and email.",
            "Return labels are available in your order tracking page.",
            "I'll send you a return label. What's your order number?"
        ],
        "tags": ["return_label"]
    },
    {
        "patterns": ["order status", "status update", "current status"],
        "responses": [
            "I can check your order status. Please share your order number.",
            "Order status is available in your account dashboard.",
            "What's your order number? I'll check the status for you."
        ],
        "tags": ["order_status"]
    },
    {
        "patterns": ["product info", "specs", "details", "features"],
        "responses": [
            "Sure! Please share the product name or link and what details you need.",
            "Product information is available on the product page. Need specific details?",
            "I can provide product specs. What product are you asking about?"
        ],
        "tags": ["product_info"]
    },
    {
        "patterns": ["bulk order", "wholesale", "large quantity"],
        "responses": [
            "We do support bulk orders. Please share the product and quantity so I can assist.",
            "Bulk orders require special approval. What products are you interested in?",
            "I can help with wholesale inquiries. What's your business email?"
        ],
        "tags": ["bulk"]
    },
    {
        "patterns": ["business account", "corporate account"],
        "responses": [
            "We offer business accounts. Please share your company name and email.",
            "Corporate accounts have special features. What's your company name?",
            "I can set up a business account for you. What's your email?"
        ],
        "tags": ["business"]
    },
    {
        "patterns": ["availability", "in stock", "stock status"],
        "responses": [
            "I can check stock for you. Please share the product name or link.",
            "Stock status is available on the product page.",
            "What product are you asking about? I'll check availability."
        ],
        "tags": ["availability"]
    },
    {
        "patterns": ["pickup", "store pickup", "local pickup"],
        "responses": [
            "Local pickup availability depends on your area. Please share your ZIP/postal code.",
            "We offer pickup at our warehouse locations. Where are you located?",
            "I can check pickup options. What's your location?"
        ],
        "tags": ["pickup"]
    },
    {
        "patterns": ["default"],
        "responses": [
            "I'm not sure how to respond to that. Here are some options you might find helpful:",
            "Could you rephrase your question or provide more details?",
            "I can help with order status, returns, tracking, and account issues. What do you need help with?"
        ],
        "tags": ["default"]
    }
]

def find_best_match(user_input):
    user_input = user_input.lower()

    # Check for exact matches first
    for category in knowledge_base:
        if category["patterns"] == ["default"]:
            continue
        for pattern in category["patterns"]:
            if pattern == user_input:
                return category

    # Check for partial matches
    for category in knowledge_base:
        if category["patterns"] == ["default"]:
            continue
        for pattern in category["patterns"]:
            if pattern in user_input or re.search(rf"\b{pattern}\b", user_input):
                return category

    # Return default category
    return knowledge_base[-1]

def get_response(user_input):
    category = find_best_match(user_input)
    responses = category["responses"]

    # Select a random response from the category
    import random
    response = random.choice(responses)

    # Generate suggestions based on the category
    suggestions = []
    if category["tags"] == ["default"]:
        suggestions = [
            "Ask about products",
            "Check order status",
            "Request a refund",
            "Track your order",
            "Contact support"
        ]
    else:
        # Generate suggestions based on the current category
        if "order" in category["tags"][0] or "tracking" in category["tags"][0]:
            suggestions = [
                "Track my order",
                "Check order status",
                "Cancel my order",
                "Request a refund"
            ]
        elif "refund" in category["tags"][0] or "return" in category["tags"][0]:
            suggestions = [
                "Return policy",
                "Request a refund",
                "Track return",
                "Exchange item"
            ]
        elif "account" in category["tags"][0]:
            suggestions = [
                "Reset password",
                "Update email",
                "Manage subscriptions",
                "View order history"
            ]
        else:
            suggestions = [
                f"Learn more about {category['tags'][0].replace('_', ' ')}",
                "Check order status",
                "Contact support"
            ]

    return {
        "response": response,
        "suggestions": suggestions,
        "category": category["tags"][0] if category["tags"] else "default"
    }

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_response", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        user_input = data.get("message", "")
        response_data = get_response(user_input)
        return jsonify(response_data)
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"response": "Sorry, something went wrong. Please try again."}), 500

if __name__ == "__main__":
    app.run(debug=True)