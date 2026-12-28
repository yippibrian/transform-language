const nodes={}
global.document={getElementById:id=>nodes[id]??={selectedIndex:0,value:0}}
eval(require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
for(let d of [0,1]){
 nodes.direction.selectedIndex=d
 for(let k=0;k<=300;k++){
 nodes.k.value=k/10;nodes.k.oninput()
 const raw=nodes.shape.innerHTML.match(/<polygon points="([^"]+)"/g)[1]
 const points=raw.split('"')[1].split(' ').map(p=>p.split(',').map(Number))
 for(let j=0;j<3;j++){
  const [x,y]=points[j], [u,v]=points[(j+1)%3]
  if(Math.abs(Math.hypot(x-u,y-v)-(d?78:130))>1e-7)throw Error("collapsed side at "+k)
 }
 if(/NaN/.test(nodes.shape.innerHTML+nodes.gear.innerHTML))throw Error()
 }
 nodes.one.onclick();console.log(nodes.state.textContent)
 if(!nodes.state.textContent.includes(' 20%'))throw Error()
 nodes.all.onclick();if(!nodes.state.textContent.includes(' 0%'))throw Error()
}
for(const d of [0,1]){
 nodes.direction.selectedIndex=d
 for(let n=0;n<=30;n++){
  nodes.k.value=n; nodes.k.oninput()
  const ticks=((d?-5:5)+6)*n%30
  if(!nodes.word.textContent.endsWith('gear '+ticks+'/30'))throw Error('phase')
  if(!nodes.observations.textContent.endsWith(['AB','BC','CA'][n%3]))throw Error('side')
 }
}
