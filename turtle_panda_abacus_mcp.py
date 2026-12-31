# Turtle Panda Abacus MCP server (stdio, no dependencies).
import json, sys
def S(p,r=None): return {'type':'object','properties':p,'required':r or []}
N={'type':'number'}
TOOLS=[
 {'name':'abacus_add','description':'Add two numbers','inputSchema':S({'a':N,'b':N},['a','b'])},
 {'name':'abacus_subtract','description':'Subtract b from a','inputSchema':S({'a':N,'b':N},['a','b'])},
 {'name':'abacus_multiply','description':'Multiply two numbers','inputSchema':S({'a':N,'b':N},['a','b'])},
 {'name':'abacus_divide','description':'Divide a by b','inputSchema':S({'a':N,'b':N},['a','b'])},
 {'name':'abacus_calculate','description':'Calculate a operation b: add|subtract|multiply|divide|power|modulo','inputSchema':S({'a':N,'b':N,'operation':{'type':'string'}},['a','b','operation'])},
 {'name':'abacus_beads','description':'Show a non-negative integer as soroban rods','inputSchema':S({'number':{'type':'integer'}},['number'])}]
def beads(n):
 if not isinstance(n,int) or n<0: raise ValueError('number must be a non-negative integer')
 rods=[{'digit':int(d),'heavenBead':1 if int(d)>=5 else 0,'earthBeads':int(d)%5} for d in str(n)]
 return json.dumps({'number':n,'rods':rods},indent=2)
def fmt(v): return str(int(v)) if float(v).is_integer() else str(v)
def call(name,a):
 a=a or {}; x=float(a.get('a',0)); y=float(a.get('b',0))
 if name=='abacus_add': return fmt(x+y)
 if name=='abacus_subtract': return fmt(x-y)
 if name=='abacus_multiply': return fmt(x*y)
 if name=='abacus_divide':
  if y==0: raise ValueError('division by zero')
  return fmt(x/y)
 if name=='abacus_beads': return beads(a.get('number'))
 if name=='abacus_calculate':
  ops={'add':lambda:x+y,'subtract':lambda:x-y,'multiply':lambda:x*y,'divide':lambda:x/y,'power':lambda:x**y,'modulo':lambda:x%y}
  if a.get('operation') not in ops: raise ValueError('unknown operation')
  return fmt(ops[a['operation']]())
 raise ValueError('Unknown tool: '+str(name))
def send(o): sys.stdout.write(json.dumps(o)+'\n'); sys.stdout.flush()
def main():
 for line in sys.stdin:
  if not line.strip(): continue
  try: m=json.loads(line)
  except Exception: continue
  mid,method,params=m.get('id'),m.get('method'),m.get('params') or {}
  try:
   if method=='initialize': send({'jsonrpc':'2.0','id':mid,'result':{'protocolVersion':params.get('protocolVersion','2024-11-05'),'capabilities':{'tools':{}},'serverInfo':{'name':'turtle-panda-abacus-mcp','version':'1.0.0'}}})
   elif method=='tools/list': send({'jsonrpc':'2.0','id':mid,'result':{'tools':TOOLS}})
   elif method=='tools/call': send({'jsonrpc':'2.0','id':mid,'result':{'content':[{'type':'text','text':call(params.get('name'),params.get('arguments'))}]}})
   elif method=='ping': send({'jsonrpc':'2.0','id':mid,'result':{}})
   elif mid is not None: send({'jsonrpc':'2.0','id':mid,'error':{'code':-32601,'message':'Method not found'}})
  except Exception as e:
   if mid is not None: send({'jsonrpc':'2.0','id':mid,'result':{'content':[{'type':'text','text':str(e)}],'isError':True}})
if __name__=='__main__': main()
