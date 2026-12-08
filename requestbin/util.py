import random
import secrets
import base64

def random_byte(gradient=None, floor=0):
    factor = gradient or 1
    max = int(255 / factor)
    return random.randint(floor, max) * factor

def solid16x16gif_datauri(r,g,b):
    return "data:image/gif;base64,R0lGODlhEAAQAIAA%sACH5BAQAAAAALAAAAAAQABAAAAIOhI+py+0Po5y02ouzPgUAOw==" \
        % base64.b64encode(bytearray([0,r,g,b,0,0])).decode("ascii")

def random_color():
    return random_byte(10, 5), random_byte(10, 5), random_byte(10, 5)

def tinyid(size=6):
    return ''.join(secrets.choice("0123456789abcdefghijklmnopqrstuvwxyz") for _ in range(size))
