import base64
import uuid
import shlex
import subprocess
from config import WEB_UPLOADDIR
from flask import current_app
from jwt import decode, PyJWTError
from core.models import ServerMode

def run_cmd(cmd):
  args = cmd if isinstance(cmd, list) else shlex.split(cmd)
  # like os.popen(cmd).read(): the command's output, also when it exits with an error
  return subprocess.run(args, capture_output=True, text=True).stdout

def initialize():
  return run_cmd(['python3', 'setup.py'])

def generate_uuid():
  return str(uuid.uuid4())[0:6]

def decode_base64(text):
  return base64.b64decode(text).decode('utf-8')

def get_identity(token):
  # Verify the token with the key and algorithm the application signs its tokens with (JWT_SECRET_KEY).
  try:
    payload = decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
  except PyJWTError:
    return None
  return payload.get('identity')

def save_file(filename, text):
  try:
    f = open(WEB_UPLOADDIR + filename, 'w')
    f.write(text)
    f.close()
  except Exception as e:
    text = str(e)
  return text

def is_level_easy():
  mode = ServerMode.query.one()
  return mode.hardened == False

def is_level_hard():
  mode = ServerMode.query.one()
  return mode.hardened == True

def set_mode(mode):
  mode = ServerMode.set_mode(mode)
