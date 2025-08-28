from sqlalchemy.orm import Session
import models
import schema

def create_product(db: Session, product: schema.ProductCreate):
    existingProduct = db.query(models.Product).filter(models.Product.name == product.name).first()
    if existingProduct:
        return("Product with this name already exists")
    
    db_product = models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def getOneProduct(db: Session, product_id: int):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        return("Product not found")
    return product


def getAllProducts(db: Session):
    return db.query(models.Product).all()

def updateProduct(db: Session, product_id: int, product: schema.ProductUpdate):
    db_product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not db_product:
        return("Product not found")
    
    if db_product.name is not None:
        db_product.name = product.name
    if db_product.price is not None:
        db_product.price = product.price
    if db_product.quantity is not None:
        db_product.quantity = product.quantity
    
    db.commit()
    db.refresh(db_product)
    return db_product


def deleteProduct(db: Session, product_id: int):
    product = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not product:
        return("Product not found")
    db.delete(product)
    db.commit()
    return("Product deleted successfully")