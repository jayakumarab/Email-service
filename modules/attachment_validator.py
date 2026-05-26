"""
Attachment Validator — blocks dangerous/programming file types.
"""
import os
from fastapi import HTTPException, UploadFile

# Blocked extensions (case-insensitive)
BLOCKED_EXTENSIONS = {
    # Programming / source code
    ".py", ".java", ".c", ".cpp", ".cs", ".go", ".rb", ".php",
    ".js", ".ts", ".rs", ".swift", ".kt", ".r", ".m",
    # Compiled / executables
    ".exe", ".dll", ".so", ".dylib", ".class", ".jar", ".war", ".ear",
    ".com", ".bat", ".cmd", ".sh", ".ps1", ".psm1", ".vbs", ".vb",
    # Containers / infra
    ".dockerfile", ".img", ".iso", ".vmdk", ".ova", ".ovf",
    # Archives that may contain the above
    ".tar",
    # Package managers / installers
    ".msi", ".deb", ".rpm", ".pkg", ".dmg", ".apk", ".ipa",
    # Notebooks
    ".ipynb",
    # SQL scripts
    ".sql",
}

# Blocked filenames (exact match, case-insensitive)
BLOCKED_FILENAMES = {
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "makefile",
}

# Max attachment size: 15 MB
MAX_ATTACHMENT_BYTES = 15 * 1024 * 1024


def validate_attachment(file: UploadFile) -> None:
    """
    Raise HTTPException(400) if the uploaded file is a blocked type or too large.
    Call this before reading the file content.
    """
    filename  = file.filename or ""
    _, ext    = os.path.splitext(filename.lower())
    basename  = os.path.basename(filename).lower()

    if ext in BLOCKED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Attachment '{filename}' is not allowed. "
                   f"File type '{ext}' is blocked for security reasons."
        )

    if basename in BLOCKED_FILENAMES:
        raise HTTPException(
            status_code=400,
            detail=f"Attachment '{filename}' is not allowed."
        )


async def read_attachment(file: UploadFile) -> tuple[str, bytes, str]:
    """
    Read and validate an attachment.
    Returns (filename, content_bytes, content_type).
    Raises HTTPException if file is too large.
    """
    validate_attachment(file)
    content = await file.read()
    if len(content) > MAX_ATTACHMENT_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"Attachment '{file.filename}' exceeds the 15 MB size limit."
        )
    return file.filename, content, file.content_type or "application/octet-stream"
