from flask import Blueprint

bp = Blueprint('function_package', __name__)

# from app.posting import 

## This is for a random process or group of process your app might need, e.g generating facebook post before being sent to the api or
## the api calls a process from here