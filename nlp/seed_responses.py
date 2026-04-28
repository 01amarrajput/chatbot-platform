"""Seed MongoDB with intent response templates."""
import os
from datetime import datetime
from pymongo import MongoClient
from dotenv import load_dotenv
load_dotenv()

client = MongoClient(os.getenv("MONGODB_URI","mongodb://localhost:27017/chatbot_platform"))
db     = client.get_default_database()
col    = db["intents"]

INTENTS = [
    {"name":"greet","trainingPhrases":["hello","hi","hey","good morning"],"responses":["Hello! Welcome to customer support. How can I help you today?","Hi there! I am your support assistant. What can I do for you?","Hey! Great to hear from you. How can I assist you?"],"priority":1},
    {"name":"goodbye","trainingPhrases":["bye","goodbye","see you","thanks bye"],"responses":["Thank you for contacting us. Have a great day!","Goodbye! Feel free to reach out if you need anything else.","Thanks for chatting with us. Take care!"],"priority":1},
    {"name":"order_status","trainingPhrases":["where is my order","order status","track my order","order update"],"responses":["I will check the status of your order {{order_id}} right away. Please hold on.","Let me look up order {{order_id}} for you. This will just take a moment.","Checking the current status of order {{order_id}} now."],"priority":2},
    {"name":"return_request","trainingPhrases":["I want to return","how to return","return my product","return policy"],"responses":["I will be happy to help you with a return for order {{order_id}}. Our return window is 30 days from delivery. Shall I initiate the process?","To process your return for {{product_name}}, I will need your order ID. Could you provide it?","Returns are easy! I can start the return for order {{order_id}} right now. Would you like to proceed?"],"priority":2},
    {"name":"refund_status","trainingPhrases":["where is my refund","refund status","when will I get refund"],"responses":["Let me check the refund status for order {{order_id}}. Refunds typically take 5 to 7 business days to appear in your account.","I will look into the refund for {{order_id}}. Please note that processing can take up to 7 business days."],"priority":2},
    {"name":"billing_enquiry","trainingPhrases":["billing issue","wrong charge","invoice query","I was overcharged"],"responses":["I can help with your billing enquiry. Could you please share your order ID or account email?","I will look into the billing issue for you. Please provide your order ID or account email to get started."],"priority":2},
    {"name":"escalate_to_agent","trainingPhrases":["talk to human","speak to agent","connect me to a person"],"responses":["I am connecting you with a live agent who can better assist you. Please hold on for a moment.","Of course! Let me transfer you to one of our support agents right away."],"priority":3},
    {"name":"complaint","trainingPhrases":["I want to complain","file a complaint","very unhappy","bad service"],"responses":["I am really sorry to hear about your experience. I am escalating this to our senior support team right away.","I sincerely apologise for the inconvenience. Let me connect you with a specialist who can resolve this for you."],"priority":3},
    {"name":"product_information","trainingPhrases":["tell me about product","product details","product features","product specs"],"responses":["I would be happy to share details about {{product_name}}. Let me pull up the product information for you.","Here are the details for {{product_name}}. What specifically would you like to know — features, pricing, or availability?"],"priority":2},
    {"name":"nlu_fallback","trainingPhrases":[],"responses":["I am sorry, I did not quite understand that. Could you rephrase your question?","I am not sure I understood. Could you please provide more details?","I did not catch that — can you try asking in a different way?"],"priority":0},
]

def seed():
    print("Seeding response database...")
    ins=upd=skp=0
    for d in INTENTS:
        d.update({"active":True,"activeVersion":"1.0","lastUpdated":datetime.utcnow()})
        r = col.update_one({"name":d["name"]},{"$set":d},upsert=True)
        if r.upserted_id: print(f"  Inserted: {d['name']}"); ins+=1
        elif r.modified_count: print(f"  Updated:  {d['name']}"); upd+=1
        else: print(f"  Skipped:  {d['name']}"); skp+=1
    print(f"Done — {ins} inserted, {upd} updated, {skp} skipped")

if __name__=="__main__": seed()
