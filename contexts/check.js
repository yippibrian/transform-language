const nodes={atom:{value:5},role:{selectedIndex:0},dial:{},reading:{}}
global.document={getElementById:id=>nodes[id]}
eval(require('fs').readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
for(let i=0;i<3;i++){
 nodes.role.selectedIndex=i;nodes.role.onchange()
 if(!nodes.reading.textContent.endsWith(['advance 5 ticks','new slope 1','60 positions'][i]))throw Error()
}
