import os

from dotenv import load_dotenv

load_dotenv()

backend_host = os.getenv("host", "0.0.0.0")
backend_port = os.getenv("port", "8000")

http_address = os.getenv("http_host")
http_port = os.getenv("http_port")

ssl_keyfile = "./keys/" + http_address + "-key.pem"
ssl_certfile = "./keys/" + http_address + ".pem"
