import os,sys
from pathlib import Path
script=Path(__file__).resolve().parents[1]/'harness.py'
os.chdir(os.environ['BEESKY_REPO'])
os.execv(sys.executable,[sys.executable,str(script),'mcp'])
