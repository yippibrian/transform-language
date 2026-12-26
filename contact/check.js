const nodes={}
global.document={getElementById:id=>nodes[id]??={selectedIndex:0,value:0}}
eval(require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
for(let d of [0,1]){
 nodes.direction.selectedIndex=d
 for(let k=0;k<=300;k++){
 nodes.k.value=k/10;nodes.k.oninput()
 if(/NaN/.test(nodes.shape.innerHTML+nodes.gear.innerHTML))throw Error()
 }
 nodes.one.onclick();console.log(nodes.state.textContent)
 if(!nodes.state.textContent.includes(' 20%'))throw Error()
 nodes.all.onclick();if(!nodes.state.textContent.includes(' 0%'))throw Error()
}
