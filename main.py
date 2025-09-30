from fastapi import Depends, FastAPI
from models import Product
from database import session, engine
import database_models  
from sqlalchemy.orm import Session


app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)

@app.get('/')
def index():
    return {"data": {"name": 'Philip', "Age": '28'}}



def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = session()

    count = db.query(database_models.Product).count()
    if count > 0:
        db.close()
        return
    # Add initial products to the database
    for product in Products:
        db_product = database_models.Product(
            id=product.id,
            name=product.name,
            price=product.price,
            description=product.description,
            quantity=product.quantity
        )
        db.add(db_product)
    db.commit()
    db.close()
    
init_db()

@app.get('/products')
def get_products(db: Session = Depends(get_db)):
    products = db.query(database_models.Product).all()
    return {'data': products}

@app.get('/product/{product_id}')
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == product_id).first()
    if product:
        return {'data': product}    
    return {'data': 'Product not found'}

@app.post('/product')
def add_product(product: Product, db: Session = Depends(get_db)):
  
    db.add(database_models.Product(**product.model_dump()))
    db.commit()

    return product


@app.put('/product/{product_id}')
def update_product(product_id: int, updated_product: Product):
    for i in range(len(Products)):
        if Products[i].id == product_id:
            Products[i] = updated_product
            return {'data': updated_product, 'message': 'Product updated successfully'}
    return {'data': 'Product not found'}

@app.delete('/product/{product_id}')
def delete_product(product_id: int):
    for i in range(len(Products)):
        if Products[i].id == product_id:
            deleted_product = Products.pop(i)
            return {'data': deleted_product, 'message': 'Product deleted successfully'}
    return {'data': 'Product not found'}