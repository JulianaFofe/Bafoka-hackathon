import html
from sqlalchemy.orm import Session
from models import Product, Message  
import openai

def parse_quantity(qty):
    try:
        return int(qty)
    except (TypeError, ValueError):
        return 0

def speech_to_text(audio_path: str):
    with open(audio_path, "rb") as f:
        transcript = openai.audio.transcriptions.create(
            file=f,
            model="whisper-1"
        )
    return transcript.text

def process_message(body: str, sender: str, db: Session) -> str:
    # Save user message
    msg = Message(sender=sender, body=body)
    db.add(msg)
    db.commit()
    db.refresh(msg)

    body_lower = body.strip().lower()

    if body_lower in ["hi", "hello", "hey"]:
        reply = "👋 Hello! Type 'products' to see available items."

    elif body_lower in ["products", "list products"]:
        products = db.query(Product).all()
        if not products:
            reply = "❌ No products available right now."
        else:
            reply = "📦 Available Products:\n"
            for p in products:
                qty = parse_quantity(p.quantity)
                stock_status = "In stock" if qty > 0 else "Out of stock"
                reply += f"- {p.id}: {p.name} ({p.price} BAF) | {stock_status}\n"

    elif body_lower.startswith("buy "):
        try:
            _, product_id = body_lower.split()
            product = db.query(Product).filter(Product.id == int(product_id)).first()
            if not product:
                reply = f"❌ Product with ID {product_id} not found."
            elif parse_quantity(product.quantity) <= 0:
                reply = f"❌ Sorry, {product.name} is out of stock."
            else:
                # Reduce stock
                product.quantity -= 1
                db.commit()
                reply = f"✅ Purchase complete! You bought {product.name}."
        except Exception as e:
            reply = f"⚠️ Error processing your request: {str(e)}"

    else:
        reply = "🤖 Sorry, I didn't understand. Try 'hi', 'products' or 'buy <id>'."

    # Save bot reply
    bot_msg = Message(sender="bot", body=reply)
    db.add(bot_msg)
    db.commit()
    db.refresh(bot_msg)

    return reply

def format_reply_twiml(reply: str) -> str:
    """Escape HTML and wrap reply in TwiML XML for Twilio"""
    safe_reply = html.escape(reply)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>{safe_reply}</Message>
</Response>"""

def format_voice_twiml(reply: str, lang: str = "en") -> str:
    """Wrap reply in TwiML <Say> for voice reply"""
    safe_reply = html.escape(reply)
    voice = "alice"
    if lang.lower() == "fr":
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="fr-FR" voice="{voice}">{safe_reply}</Say>
</Response>"""
    else: 
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say language="en-US" voice="{voice}">{safe_reply}</Say>
</Response>"""
