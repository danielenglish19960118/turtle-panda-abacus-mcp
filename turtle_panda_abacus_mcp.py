# Turtle Panda Abacus MCP server (stdio, no dependencies).
import json, sys
def S(p,r=None): return {'type':'object','properties':p,'required':r or []}
A={'type':'number','description':'First operand (a).'}
B={'type':'number','description':'Second operand (b).'}
TOOLS=[
{'name':'abacus_add','description':'Add two numbers and return the sum as text. Use for a single addition when the operation is already known; use abacus_calculate when the operation is chosen dynamically or is power/modulo. Example: {"a":12,"b":30} returns 42.','inputSchema':S({'a':A,'b':B},['a','b'])},
{'name':'abacus_subtract','description':'Subtract b from a and return the difference as text. Use for a single subtraction when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {"a":50,"b":8} returns 42.','inputSchema':S({'a':A,'b':B},['a','b'])},
{'name':'abacus_multiply','description':'Multiply two numbers and return the product as text. Use for a single multiplication when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {"a":6,"b":7} returns 42.','inputSchema':S({'a':A,'b':B},['a','b'])},
{'name':'abacus_divide','description':'Divide a by b and return the quotient as text; errors on division by zero. Use for a single division when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {"a":84,"b":2} returns 42.','inputSchema':S({'a':A,'b':B},['a','b'])},
{'name':'abacus_calculate','description':'Calculate a <operation> b where operation is add, subtract, multiply, divide, power, or modulo. Use when the operation is selected at runtime, or for power and modulo which have no dedicated tools; prefer abacus_add/subtract/multiply/divide when the operation is fixed. Example: {"a":2,"b":5,"operation":"power"} returns 32.','inputSchema':S({'a':A,'b':B,'operation':{'type':'string','description':'Operation to apply: add, subtract, multiply, divide, power, or modulo.','enum':['add','subtract','multiply','divide','power','modulo']}},['a','b','operation'])},
{'name':'abacus_beads','description':'Show a non-negative integer as soroban (Japanese abacus) rods: each rod reports its digit, heaven bead (worth 5), and earth beads (worth 1 each). Use to teach or visualize how a number sits on a soroban, not to compute arithmetic. Example: {"number":42}.','inputSchema':S({'number':{'type':'integer','description':'Non-negative integer to represent as soroban rods, e.g. 42.'}},['number'])}]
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
  if a.get('operation')=='divide' and y==0: raise ValueError('division by zero')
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
   elif mid is not None: send({'jsonrpc':'2.0','id':mid,'error':{'code':-32601,'message':'Method not found: '+str(method)}})
  except Exception as e:
   if mid is not None: send({'jsonrpc':'2.0','id':mid,'result':{'content':[{'type':'text','text':str(e)}],'isError':True}})
if __name__=='__main__': main()
