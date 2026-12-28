import asyncio
from pathlib import Path
from fastapi import UploadFile
from database import asyncsessionlocal
from services.upload_service import upload_document

pdf_path = Path(__file__).parent / "fixtures" / "Graduation_Project_Proposals  .pdf"

async def seed():
    with pdf_path.open("rb") as f:
        upload = UploadFile(filename=pdf_path.name, file=f)
        async with asyncsessionlocal() as session:
            await upload_document(file=upload, session=session)
    print("Seeded:", pdf_path.name)

asyncio.run(seed())