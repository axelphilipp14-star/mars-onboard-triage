import sys,json
t=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'template.html')).read()
d=open(sys.argv[1]).read().replace('</','<\\/')
open(sys.argv[2],'w').write(t.replace('/*DATA*/',d))
