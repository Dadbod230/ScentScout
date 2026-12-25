from pathlib import Path
from store import load,save
from ui import run
if __name__=='__main__':
    run(Path(__file__).resolve().parent/'wishlist.json')
