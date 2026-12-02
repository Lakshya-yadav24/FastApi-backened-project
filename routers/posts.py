from fastapi import APIRouter, Depends, HTTPException ,Query
from sqlalchemy.orm import Session ,joinedload
from sqlalchemy.exc import IntegrityError
import models
import schemas
from database import get_db
from dependencies import get_current_user

router = APIRouter(
    prefix="/posts",
    tags=["Posts"]
)

@router.post("/", response_model=schemas.PostResponse)
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    db_post = models.Post(
        title=post.title,
        content=post.content,
        user_id=current_user.id
    )

    try:
        db.add(db_post)
        db.commit()
        db.refresh(db_post)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database constraint violation"
        )

    return db_post


@router.get("/", response_model=list[schemas.PostResponse])
def get_posts(
    skip: int =  Query(default = 0,ge=0),
    limit: int = Query(default = 10,ge=1,le=100),
    user_id: int | None = None,
    title: str | None = None,
    sort_by: str = "id",
    order: str = "asc",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Post).options(joinedload(models.Post.owner))

    if user_id is not None:
        query = query.filter(models.Post.user_id == user_id)

    if title is not None:
        query = query.filter(models.Post.title.ilike(f"%{title}%"))

    if sort_by == "id":
        if order == "asc":
            query = query.order_by(models.Post.id.asc())
        else:
            query = query.order_by(models.Post.id.desc())

    elif sort_by == "title":
        if order == "asc":
            query = query.order_by(models.Post.title.asc())
        else:
            query = query.order_by(models.Post.title.desc())
    
    posts = query.offset(skip).limit(limit).all()
    return posts


@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
    ):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    if (
        post.user_id != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to access this post"
        )

    return post

@router.put("/{post_id}", response_model=schemas.PostResponse)
def update_post(
    post_id: int,
    post_data: schemas.PostUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    if (
        post.user_id != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to update this post"
        )

    post.title = post_data.title
    post.content = post_data.content

    db.commit()
    db.refresh(post)

    return post

@router.patch("/{post_id}", response_model=schemas.PostResponse)
def patch_post(
    post_id: int,
    post_data: schemas.PostPatch,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    if (
        post.user_id != current_user.id
        and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to make changes to this post"
        )
    update_data = post_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if value is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null"
            )
       
        setattr(post, field, value)

    db.commit()
    db.refresh(post)

    return post


@router.delete("/{post_id}")
def delete_post(post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
    ):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    if (
       post.user_id != current_user.id
    and current_user.role != "admin"
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to delete this post"
        )

    db.delete(post)
    db.commit()

    return {"detail": "Post deleted successfully"}
