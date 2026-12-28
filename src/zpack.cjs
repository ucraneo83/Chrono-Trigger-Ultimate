// Packs blocks for the 65816 unpacker in zpack.asm. The bit stream is the ZX0 scheme (Einar Saukas): literals, a copy from the
// last distance, or a copy from a new distance; lengths as interlaced Elias gamma codes. This packer and the unpacker are our own.
// stdin: blocks, each with a 16-bit length. stdout: packed blocks, each with a 16-bit length.
const fs=require("fs")
const G=new Uint8Array(65537);for(let v=1;v<65537;v++)G[v]=2*(31-Math.clz32(v))+1
function pack(s,start=0){                                       // s: dictionary of `start` bytes, then the block
 const n=s.length;if(n===start)return Buffer.alloc(0)
 // cost after a copy (A) and after literals (B), with the last distance and how we got there
 const INF=1e9,A=new Int32Array(n+1).fill(INF),B=new Int32Array(n+1).fill(INF),Ad=new Int32Array(n+1),Bd=new Int32Array(n+1)
 const Al=new Int32Array(n+1),Bl=new Int32Array(n+1),Ar=new Uint8Array(n+1)   // Ar 1: copy from the last distance
 const head3=new Int32Array(1<<16).fill(-1),head2=new Int32Array(1<<16).fill(-1),prev=new Int32Array(n).fill(-1)
 const h3=i=>((s[i]*40503)^(s[i+1]*10007)^(s[i+2]*251))&65535
 const same=(p,i)=>{let l=0,m=n-i;while(l<m&&s[p+l]===s[i+l])l++;return l}
 A[start]=0;Ad[start]=1
 for(let i=0;i<n;i++){
  if(i<start){if(i+2<n){head2[s[i]|s[i+1]<<8]=i;const h=h3(i);prev[i]=head3[h];head3[h]=i}continue}
  // literals, only after a copy (or at the start, where the first type bit is not written)
  if(A[i]<INF){
   const m=n-i,c=A[i]+(i>start?1:0)
   for(let l=1;l<=m;l++){
    const q=c+G[l]+8*l
    if(q<B[i+l]){B[i+l]=q;Bd[i+l]=Ad[i];Bl[i+l]=l}
    if(l>=40&&(l&15)&&l!==m)l=Math.min(m,(l|15)+1)-1
    if(l>1500)break
   }
  }
  // the last distance again, only after literals
  if(B[i]<INF&&i>=Bd[i]){
   const l=same(i-Bd[i],i),c=B[i]+1
   for(let k=l;k>0;k=k>200?Math.max(200,k-97):k-1){const q=c+G[k];if(q<A[i+k]){A[i+k]=q;Ad[i+k]=Bd[i];Al[i+k]=k;Ar[i+k]=1}}
  }
  // a new distance, after either
  const from=i===start?INF:Math.min(A[i],B[i])                   // a block starts with literals
  if(i+1<n){
   const k2=s[i]|s[i+1]<<8;let best=1
   const tryAt=p=>{
    if(best<n-i&&s[p+best]!==s[i+best])return 0
    const l=same(p,i);if(l<=best)return l
    const d=i-p,hi=(d-1>>7)+1;if(hi>254)return l
    const c=from+1+G[hi]+8                                        // the length's first bit sits in the distance byte
    for(let k=best+1;k<=l;k=k>200&&k+97<l?k+97:k+1){const q=c+G[k-1]-1;if(q<A[i+k]){A[i+k]=q;Ad[i+k]=d;Al[i+k]=k;Ar[i+k]=0}}
    best=l;return l
   }
   if(from<INF){
    if(head2[k2]>=0)tryAt(head2[k2])
    if(i+2<n){let t=0;for(let p=head3[h3(i)];p>=0&&t<160;p=prev[p],t++)if(tryAt(p)>=1200)break}
   }
   head2[k2]=i;if(i+2<n){const h=h3(i);prev[i]=head3[h];head3[h]=i}
  }
 }
 const steps=[];let p=n,lit=B[n]<A[n]
 while(p>start){
  if(lit){steps.push([0,Bl[p],0]);p-=Bl[p];lit=false}
  else{const l=Al[p],r=Ar[p],d=Ad[p];steps.push([r?1:2,l,d]);p-=l;lit=r?true:!(A[p]<=B[p]);if(p<=start)break}
 }
 steps.reverse()
 const o=[];let at=-1,mask=0
 const bit=b=>{if(!mask){at=o.length;o.push(0);mask=128}if(b)o[at]|=mask;mask>>=1}
 const gamma=(v,skip)=>{let i=1<<(31-Math.clz32(v));const b=[];while(i>>=1){b.push(0,v&i?1:0)}b.push(1);if(skip)o[o.length-1]|=b.shift();b.forEach(bit)}
 let q=start,first=true
 for(const [t,l,d] of steps){
  if(t===0){if(!first)bit(0);gamma(l);for(let k=0;k<l;k++)o.push(s[q+k])}
  else if(t===1){bit(0);gamma(l)}
  else{bit(1);gamma((d-1>>7)+1);o.push((127-(d-1&127))<<1);gamma(l-1,true)}
  q+=l;first=false
 }
 bit(1);gamma(256)
 if(q!==n)throw Error("length "+q+" of "+n)
 return Buffer.from(o)
}
module.exports={pack}
if(require.main===module){
 const b=fs.readFileSync(0),r=[]
 const d=b.readUInt16LE(0),dict=b.subarray(2,2+d)                 // stdin starts with the dictionary
 for(let i=2+d;i<b.length;){const n=b.readUInt16LE(i);i+=2;const z=pack(Buffer.concat([dict,b.subarray(i,i+n)]),d);i+=n;const h=Buffer.alloc(2);h.writeUInt16LE(z.length);r.push(h,z)}
 process.stdout.write(Buffer.concat(r))
}
