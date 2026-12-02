from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter( prefix="/products",
    tags=["Products"]
    )

@router.post(
    "/",
    response_model=schemas.ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_products(
    product: schemas.Product,
    db: Session = Depends(get_db)
):
    new_product = models.Product(
        name=product.name,
        price=product.price,
        instock=product.instock
    )
    try :
        db.add(new_product)
        db.commit()
        db.refresh(new_product)
    except Exception:
        db.rollback()
        raise
    return new_product

@router.get("/test-error")
def test_error():
    raise HTTPException(
        status_code=400,
        detail="Something went wrong"
    )

@router.get("/test-unhandled-error")
def test_unhandled_error():
    raise ValueError("Something failed unexpectedly")


@router.get("/", response_model=list[schemas.ProductResponse])
def get_products(db: Session = Depends(get_db)):
    products = db.query(models.Product).all()
    return products


@router.get(
    "/{product_id}",
    response_model=schemas.ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@router.put(
    "/{product_id}",
    response_model=schemas.ProductResponse
)
def replace_product(
    product_id: int,
    product: schemas.Product,
    db: Session = Depends(get_db)
):
    existing_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if existing_product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    existing_product.name = product.name
    existing_product.price = product.price
    existing_product.instock = product.instock

    db.commit()
    db.refresh(existing_product)

    return existing_product


@router.patch(
    "/{product_id}",
    response_model=schemas.ProductResponse
)
def update_product(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db)
):
    existing_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if existing_product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    updates = product_update.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    for field, value in updates.items():
        setattr(existing_product, field, value)

    db.commit()
    db.refresh(existing_product)

    return existing_product


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    existing_product = db.query(models.Product).filter(
        models.Product.id == product_id
    ).first()

    if existing_product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    db.delete(existing_product)
    db.commit()


