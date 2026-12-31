#!/usr/bin/env node
// Turtle Panda Abacus MCP server (stdio, no dependencies): arithmetic + soroban beads.
import readline from "node:readline";
const S=(p,r)=>({type:"object",properties:p,required:r||[]});
const N={type:"number"};
const tools=[
{name:"abacus_add",description:"Add two numbers",inputSchema:S({a:N,b:N},["a","b"])},
{name:"abacus_subtract",description:"Subtract b from a",inputSchema:S({a:N,b:N},["a","b"])},
{name:"abacus_multiply",description:"Multiply two numbers",inputSchema:S({a:N,b:N},["a","b"])},
{name:"abacus_divide",description:"Divide a by b",inputSchema:S({a:N,b:N},["a","b"])},
{name:"abacus_calculate",description:"Calculate a <operation> b where operation is add|subtract|multiply|divide|power|modulo",inputSchema:S({a:N,b:N,operation:{type:"string"}},["a","b","operation"])},
{name:"abacus_beads",description:"Show a non-negative integer as soroban (Japanese abacus) rods: heaven bead = 5, earth beads = 1 each",inputSchema:S({number:{type:"integer"}},["number"])}];
function beads(n){if(!Number.isInteger(n)||n<0)throw new Error("number must be a non-negative integer");const rods=String(n).split("").map(d=>{const v=+d;return{digit:v,heavenBead:v>=5?1:0,earthBeads:v%5};});return JSON.stringify({number:n,rods,display:rods.map(r=>(r.heavenBead?"●":"○")+"|"+"●".repeat(r.earthBeads)+"○".repeat(4-r.earthBeads)).join(" ")},null,2);}
function call(name,a={}){const x=Number(a.a),y=Number(a.b);
 switch(name){
  case "abacus_add":return String(x+y);
  case "abacus_subtract":return String(x-y);
  case "abacus_multiply":return String(x*y);
  case "abacus_divide":if(y===0)throw new Error("division by zero");return String(x/y);
  case "abacus_beads":return beads(a.number);
  case "abacus_calculate":{
   const ops={add:x+y,subtract:x-y,multiply:x*y,divide:y===0?(()=>{throw new Error("division by zero")})():x/y,power:x**y,modulo:x%y};
   if(!(a.operation in ops))throw new Error("unknown operation: "+a.operation);
   return String(ops[a.operation]);}
  default:throw new Error("Unknown tool: "+name);}}
const send=o=>process.stdout.write(JSON.stringify(o)+"\n");
const rl=readline.createInterface({input:process.stdin});
rl.on("line",line=>{if(!line.trim())return;let m;try{m=JSON.parse(line)}catch{return}
 const{id,method,params}=m;
 try{
  if(method==="initialize")send({jsonrpc:"2.0",id,result:{protocolVersion:params?.protocolVersion||"2024-11-05",capabilities:{tools:{}},serverInfo:{name:"turtle-panda-abacus-mcp",version:"1.0.0"}}});
  else if(method==="tools/list")send({jsonrpc:"2.0",id,result:{tools}});
  else if(method==="tools/call")send({jsonrpc:"2.0",id,result:{content:[{type:"text",text:call(params.name,params.arguments)}]}});
  else if(method==="ping")send({jsonrpc:"2.0",id,result:{}});
  else if(id!==undefined)send({jsonrpc:"2.0",id,error:{code:-32601,message:"Method not found: "+method}});
 }catch(e){if(id!==undefined)send({jsonrpc:"2.0",id,result:{content:[{type:"text",text:String(e.message||e)}],isError:true}});}});
