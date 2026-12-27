import os
import uuid

ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"]

def save_photo(file):
    if file is None or file.filename == "":
        return (None, None)

    extension = os.path.splitext(file.filename)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        return(None, "only JPG and PNG photos are allowed.")

    start = file.read(8)
    file.seek(0)

    if extension == ".png":
        correct_start = b"\x89PNG\r\n\x1a\n"
    else:
        correct_start = b"\xff\xd8\xff"    

    if not start.startswith(correct_start):
        return(None, "This file is not a real JPG or PNG photo.") 

    size = len(file.read())
    file.seek(0)


    if size > 5 * 1024 * 1024:
        return (None, "The photo is too big. maximum is 5 MB.")

    filename = uuid.uuid4().hex + extension
    project_folder = os.path.dirname(os.path.abspath(__file__))
    path =os.path.join(project_folder, "uploads", filename)
    file.save(path)

    return (filename, None)