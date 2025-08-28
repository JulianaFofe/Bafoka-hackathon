import shutil
import tempfile
from fastapi import FastAPI, Form, Response, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from messaging import process_message, format_reply_twiml, speech_to_text
from product import create_product, getOneProduct, getAllProducts, updateProduct, deleteProduct
from schema import ProductBase, ProductCreate, ProductUpdate, ProductOut
import logging

app = FastAPI()
log = logging.getLogger("uvicorn.error")

# Create tables
Base.metadata.create_all(bind=engine)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- Twilio Webhook -----------------
@app.post("/twilio-webhook")
async def twilio_webhook(
    Body: str = Form(None),  # Text message (optional if audio)
    From: str = Form(...),
    RecordingUrl: str = Form(None),  # Twilio voice recording URL
    db: Session = Depends(get_db)
):
    """
    Handles incoming WhatsApp/SMS text and voice messages.
    - Text: Body
    - Voice: RecordingUrl
    """
    log.info(f"Incoming message from {From}: Body={Body}, RecordingUrl={RecordingUrl}")

    # If voice message, download and convert to text
    if RecordingUrl:
        import requests
        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            r = requests.get(RecordingUrl, stream=True)
            if r.status_code == 200:
                r.raw.decode_content = True
                shutil.copyfileobj(r.raw, tmp)
                tmp.flush()
                Body = speech_to_text(tmp.name)
                log.info(f"Transcribed voice message: {Body}")
            else:
                Body = "⚠️ Could not download voice message."

    # Process message
    reply = process_message(Body, From, db)
    log.info(f"Reply to send: {reply}")

    return Response(content=format_reply_twiml(reply), media_type="application/xml")

# ---------------- CRUD Products -----------------
@app.post("/product/", response_model=ProductBase)
def create_products(product: ProductCreate, db: Session = Depends(get_db)):
    return create_product(db=db, product=product)

@app.get("/product/{product_id}", response_model=ProductOut)
def read_product(product_id: int, db: Session = Depends(get_db)):
    return getOneProduct(db=db, product_id=product_id)

@app.get("/products/", response_model=list[ProductOut])
def read_products(db: Session = Depends(get_db)):
    return getAllProducts(db=db)

@app.put("/product/{product_id}", response_model=ProductOut)
def update_product(product_id: int, product: ProductUpdate, db: Session = Depends(get_db)):
    return updateProduct(db=db, product_id=product_id, product=product)

@app.delete("/product/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    return deleteProduct(db=db, product_id=product_id)

# ---------------- Test Root -----------------
@app.get("/")
def root():
    return {"message": "Chatbot server is running!"}
