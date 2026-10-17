import re, sys
t = open(sys.argv[1]).read()
t = re.sub(r'/#([0-9A-Fa-f]{2})', lambda m: '<%s>' % m.group(1), t)
t = t.replace('/', '')
open(sys.argv[2], 'w').write(t)
