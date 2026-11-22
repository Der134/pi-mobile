from run import *
r=run('description-boundary-r3',['python',str(ROOT/'description-boundary-r3.py')],ROOT);assert r['exitCode']==1
print('expected boundary rejection retained')
