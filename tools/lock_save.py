"""Locks a save file with a fresh star code. usage: lock_save.py save.json outdir codefile"""
import sys,json,secrets,pathlib
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
rec=json.loads(pathlib.Path(sys.argv[1]).read_text().splitlines()[0]);rec=rec.get('data',rec)
assert rec['v']==3 and rec['starsBy']
code='-'.join(''.join(secrets.choice('ABCDEFGHJKMNPQRSTVWXYZ23456789') for _ in range(4)) for _ in range(3))
salt,iv=secrets.token_bytes(16),secrets.token_bytes(12)
key=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=600000).derive(code.replace('-','').encode())
pathlib.Path(sys.argv[2],'save.bin').write_bytes(salt+iv+AESGCM(key).encrypt(iv,json.dumps(rec,separators=(',',':'),ensure_ascii=False).encode(),None))
p=pathlib.Path(sys.argv[3]);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(code);p.chmod(0o600)
print('locked',sum(rec['starsBy'].values()),'stars,',len(rec['stickers']),'stickers,',len(rec['shows']),'shows')
