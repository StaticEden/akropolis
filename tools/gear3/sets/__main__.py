import json
from . import SETS, META
print(json.dumps({s: dict(slots=list(SETS[s]), **META[s]) for s in SETS}, indent=1))
