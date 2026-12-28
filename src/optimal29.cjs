// Minimum byte cost for the existing 65C816 literal / copy decoder.
const fs=require("fs"),b=fs.readFileSync(0),result=[]
function pack(s){
 const n=s.length,prev=new Int32Array(n),head=new Map()
 for(let i=0;i+2<n;i++){
  const k=s.readUIntLE(i,3)
  prev[i]=head.get(k)??-1
  head.set(k,i)
 }
 const cost=new Int32Array(n+1),len=new Uint16Array(n),off=new Uint16Array(n)
 for(let i=n-1;i>=0;i--){
  let best=1e6,run=0,dist=0
  for(let j=1,l=Math.min(127,n-i);j<=l;j++){
   let c=j+1+cost[i+j]
   if(c<=best){best=c;run=j}
  }
  const limit=Math.min(265,n-i)
  let covered=2
  for(let p=prev[i];covered<limit && p>=0 && i-p<=4095;p=prev[p]){
   if(s[p+covered]!==s[i+covered])continue
   let l=3
   while(l<limit && s[p+l]===s[i+l])l++
   for(let j=covered+1;j<=l;j++){
    let c=(j>=10?3:2)+cost[i+j]
    if(c<best || c===best && j>run){best=c;run=j;dist=i-p}
   }
   if(l>covered)covered=l
  }
  cost[i]=best;len[i]=run;off[i]=dist
 }
 let out=Buffer.alloc(cost[0]+3),j=2
 out.writeUInt16LE(cost[0]+1)
 for(let i=0;i<n;i+=len[i]){
  let l=len[i],d=off[i]
  if(!d){out[j++]=l;s.copy(out,j,i,i+l);j+=l}
  else{
   out[j++]=128+16*(Math.min(10,l)-3)+(d>>8);out[j++]=d&255
   if(l>=10)out[j++]=l-10
  }
 }
 if(j!==out.length-1)throw Error('Length mismatch')
 return out
}
for(let i=0;i<b.length;){
 const n=b.readUInt16LE(i);i+=2
 result.push(pack(b.subarray(i,i+n)));i+=n
}
process.stdout.write(Buffer.concat(result))
