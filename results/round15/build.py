"""Stage an independent image for handoff/windows/package_task2.py."""
from pathlib import Path
import subprocess as sp, sys, tempfile, hashlib
def docker(*args):
    return sp.check_output(['docker',*map(str,args)],text=True).strip()
src,dst = sys.argv[1:3]
path='/root/letools-learning/kuavo_deploy/'
cid=docker('create','--platform','linux/amd64',src)
try:
    with tempfile.TemporaryDirectory() as work:
        local=Path(work)/'logging_utils.py'
        remote=cid+':'+path+'utils/logging_utils.py'
        docker('cp',remote,local)
        base=local.read_text()
        fix='''
# ROS Noetic walks the stack indefinitely in findCaller on Python 3.12.
# Use the standard implementation only in this deployment process.
from rosgraph.roslogging import RospyLogger
RospyLogger.findCaller = logging.Logger.findCaller
'''
        anchor='from termcolor import colored\n'
        assert base.count(anchor)==1 and 'RospyLogger.findCaller' not in base
        local.write_text(base.replace(anchor,anchor+fix))
        compile(local.read_text(),str(local),'exec')
        print('logging_utils',hashlib.sha256(local.read_bytes()).hexdigest())
        docker('cp',local,remote)
    if len(sys.argv)==4:
        for name in ['sim_auto_test.py','reflex.py']:
            docker('cp',Path(sys.argv[3])/name,cid+':'+path+'src/eval/'+name)
    print(docker('commit',cid,dst))
finally:
    docker('rm',cid)
