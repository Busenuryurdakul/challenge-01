from pathlib import Path
import shutil
here=Path(__file__).resolve().parent
team=here.parents[1]
for name in ('src','edge','configs','schemas','examples','tests/fixtures'):
    shutil.copytree(team/name,here/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
for name in ('test_assembly_recipe','test_contracts','test_mcra','test_metrics','test_recover','test_scale_check','test_state_graph','test_verify'):
    shutil.copy(team/'tests'/(name+'.py'),here/'tests')
