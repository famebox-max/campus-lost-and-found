from io import BytesIO
from werkzeug.datastructures import FileStorage
from photos import save_photo


def try_file(name, data):
    fake_file = FileStorage(stream=BytesIO(data), filename=name)
    print(name, save_photo(fake_file))


try_file("good.JPG", b"\xff\xd8\xff" + b"hello")
try_file("good.png", b"\x89PNG\r\n\x1a\n" + b"hello")
try_file("animation.gif", b"GIF89a")
try_file("renamed_text.jpg", b"just some text")
try_file("big.jpg", b"\xff\xd8\xff" + b"0" * (6 * 1024 * 1024))