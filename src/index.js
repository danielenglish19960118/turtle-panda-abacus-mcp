#!/usr/bin/env node
// Turtle Panda Abacus MCP server (stdio, no dependencies): arithmetic + soroban beads.
import readline from "node:readline";
const S=(p,r)=>({type:"object",properties:p,required:r||[]});
const A={type:"number",description:"First operand (a)."};
const B={type:"number",description:"Second operand (b)."};
const tools=[
{name:"abacus_add",description:"Add two numbers and return the sum as text. Use for a single addition when the operation is already known; use abacus_calculate when the operation is chosen dynamically or is power/modulo. Example: {\"a\":12,\"b\":30} returns 42.",inputSchema:S({a:A,b:B},["a","b"])},
{name:"abacus_subtract",description:"Subtract b from a and return the difference as text. Use for a single subtraction when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {\"a\":50,\"b\":8} returns 42.",inputSchema:S({a:A,b:B},["a","b"])},
{name:"abacus_multiply",description:"Multiply two numbers and return the product as text. Use for a single multiplication when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {\"a\":6,\"b\":7} returns 42.",inputSchema:S({a:A,b:B},["a","b"])},
{name:"abacus_divide",description:"Divide a by b and return the quotient as text; errors on division by zero. Use for a single division when the operation is already known; use abacus_calculate for dynamic operations, power, or modulo. Example: {\"a\":84,\"b\":2} returns 42.",inputSchema:S({a:A,b:B},["a","b"])},
{name:"abacus_calculate",description:"Calculate a <operation> b where operation is add, subtract, multiply, divide, power, or modulo. Use when the operation is selected at runtime, or for power and modulo which have no dedicated tools; prefer abacus_add/subtract/multiply/divide when the operation is fixed. Example: {\"a\":2,\"b\":5,\"operation\":\"power\"} returns 32.",inputSchema:S({a:A,b:B,operation:{type:"string",description:"Operation to apply: add, subtract, multiply, divide, power, or modulo.",enum:["add","subtract","multiply","divide","power","modulo"]}},["a","b","operation"])},
{name:"abacus_beads",description:"Show a non-negative integer as soroban (Japanese abacus) rods: each rod reports its digit, heaven bead (worth 5), and earth beads (worth 1 each). Use to teach or visualize how a number sits on a soroban, not to compute arithmetic. Example: {\"number\":42}.",inputSchema:S({number:{type:"integer",description:"Non-negative integer to represent as soroban rods, e.g. 42."}},["number"])}];
function beads(n){if(!Number.isInteger(n)||n<0)throw new Error("number must be a non-negative integer");const rods=String(n).split("").map(d=>{const v=+d;return{digit:v,heavenBead:v>=5?1:0,earthBeads:v%5};});return JSON.stringify({number:n,rods});}
function call(name,a={}){const x=Number(a.a),y=Number(a.b);
switch(name){
case "abacus_add":return String(x+y);
case "abacus_subtract":return String(x-y);
case "abacus_multiply":return String(x*y);
case "abacus_divide":if(y===0)throw new Error("division by zero");return String(x/y);
case "abacus_beads":return beads(a.number);
case "abacus_calculate":{
if(a.operation==="divide"&&y===0)throw new Error("division by zero");
const ops={add:x+y,subtract:x-y,multiply:x*y,divide:x/y,power:x**y,modulo:x%y};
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
