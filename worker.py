"""Run bounded exploratory tests in a separate, time-limited process."""
import sys
from pathlib import Path
from explorer import explore

if __name__=='__main__':
    result=explore(Path(sys.argv[1]),Path(sys.argv[2]))
    sys.exit(0 if result['status']=='REVIEW_READY' else 1)
