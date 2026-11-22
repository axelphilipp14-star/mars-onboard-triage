import sys,json
t=open('/home/claude/demo/template.html').read()
d=open(sys.argv[1]).read().replace('</','<\\/')
open(sys.argv[2],'w').write(t.replace('/*DATA*/',d))
