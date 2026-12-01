import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
old = "src: onb ? 'board' : 'vehicles', cls: v.cls, type: v.type, code: v.code,"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, "src: onb ? 'board' : 'vehicles', cls: v.cls, type: v.type, model: v.model, code: v.code,")
open(p, 'w', encoding='utf-8').write(s); print('ok', p)
