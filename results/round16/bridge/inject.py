"""Apply the C hook to an unmodified copy of the audited evaluator."""
from pathlib import Path
import hashlib,sys
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b9edb255ba93c99b90ad47d15f55373f213bf2aa26132448c302e685aff9d483'
s=raw.decode()
a='        average_exec_time = 0'
b='                    observation, reward, terminated, truncated, info = env.step(numpy_action)'
assert s.count(a)==s.count(b)==1
s=s.replace(a,'        from kuavo_deploy.src.eval.reflex import Grip\n        grip = Grip(env.unwrapped)\n'+a)
s=s.replace(b,'                    numpy_action = grip.apply(numpy_action.copy())\n'+b)
compile(s,'sim_auto_test.py','exec')
with Path(__file__).with_name('sim_auto_test.py').open('xb') as f:f.write(s.encode())
