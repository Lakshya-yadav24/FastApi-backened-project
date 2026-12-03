from fastapi import APIRouter, UploadFile, File ,HTTPException
from pathlib import Path
import uuid
from fastapi.responses import FileResponse

router = APIRouter(
    prefix="/files",
    tags=["Files"]
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png"
}

MAX_FILE_SIZE = 2 * 1024 * 1024

def validate_image(contents: bytes):

    if contents.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    if contents.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    return None


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG and PNG images are allowed"
        )

    contents = await file.read(MAX_FILE_SIZE + 1)

    detected_type = validate_image(contents)

    if detected_type is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file. Only genuine JPEG and PNG images are allowed."
    )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="File size exceeds 2 MB"
        )

    file_extension = Path(file.filename).suffix

    unique_filename = f"{uuid.uuid4()}{file_extension}"

    file_path = UPLOAD_DIR / unique_filename


    with open(file_path, "wb") as f:
        f.write(contents)

    return {
        "filename": unique_filename,
        "message": "File uploaded successfully"
    }

@router.get("/download/{filename}")
def download_file(filename: str):

    file_path = (UPLOAD_DIR / filename).resolve()
    upload_directory = UPLOAD_DIR.resolve()

    if not file_path.is_relative_to(upload_directory):
        raise HTTPException(
            status_code=400,
            detail="Invalid file path"
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )

    return FileResponse(
        path=file_path,
        filename=file_path.name
    )
