"""Apply only the unit adaptor to a separate copy of the audited v1.1 evaluation file."""
import hashlib
import sys
from pathlib import Path

raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b9edb255ba93c99b90ad47d15f55373f213bf2aa26132448c302e685aff9d483'
src=raw.decode()
src=src.replace('        average_exec_time = 0','        from kuavo_deploy.src.eval.reflex import Grip\n        grip = Grip()\n        average_exec_time = 0',1)
src=src.replace('                        observation = preprocessor(observation)','                        grip.observe(observation)\n                        observation = preprocessor(observation)',1)
src=src.replace('                    observation, reward, terminated, truncated, info = env.step(numpy_action)','                    numpy_action = grip.apply(numpy_action.copy())\n                    observation, reward, terminated, truncated, info = env.step(numpy_action)',1)
assert src.count("grip.")==2
out=Path(__file__).with_name("sim_auto_test.py")
with out.open("xb") as f:
    f.write(src.encode())
