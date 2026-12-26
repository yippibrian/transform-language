const nodes={}
global.document={getElementById:id=>nodes[id]??={selectedIndex:0}}
eval(require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
function check(a,b,same){
 if(!nodes.a.innerHTML.includes('0x'+a)||!nodes.b.innerHTML.includes('0x'+b)||nodes.comparison.textContent.startsWith('All')!==same)throw Error()
}
check(1030,1010,true)
nodes.edit.onclick();check(1020,1000,false)
nodes.reset.onclick();nodes.backup.onclick();check(1010,1010,true)
nodes.edit.onclick();check(1000,1000,true)
