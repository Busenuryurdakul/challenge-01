from stress_extra import run
from pathlib import Path
import json
for name,file in [('pilot','pilot.onnx'),('robust','model/robust.onnx')]:
    if not Path(file).exists():continue
    for title,root in [('original',Path('.')),('new',Path('independent'))]:
        target=Path(name+'_'+title+'.json')
        report=run(root,file)
        target.write_text(json.dumps(report,indent=2))
        print(target,[(k,v['total']['tp'],v['total']['fp']) for k,v in report['results'].items()])
