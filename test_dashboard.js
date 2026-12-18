// Node 18+ smoke test of the embedded dashboard logic without a browser.
const assert=require('node:assert/strict'),vm=require('node:vm')
const dom={}; let exported
const document={
 getElementById(id){return dom[id]??={value:id==='mode'?'ft7':id==='decay'?'70':'',add(){}}},
 createElement(){return {click(){}}}
}
const js=require('node:fs').readFileSync(__dirname+'/results/index.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(js,{document,Option:function(){},Blob,URL:{createObjectURL(blob){exported=blob}},setTimeout(){}})
assert.match(dom.waivers.textContent,/952 zero-fee fills/);
assert.match(dom.cards.innerHTML,/35\.09%/)
assert.match(dom.insight.textContent,/leads paid/)
dom.mo.value='2025-12';dom.mo.oninput()
assert.match(dom.insight.textContent,/No complete/)
dom.mo.value='';dom.ch.value='Referral';dom.mode.value='r30';dom.ch.oninput()
const before=dom.economics.innerHTML
dom.decay.value='40';dom.decay.oninput()
assert.notEqual(before,dom.economics.innerHTML)
dom.save.onclick()
exported.text().then(x=>{assert.equal(x.split('\n').length,7);console.log('Dashboard checks passed')})
dom.ch.value='';dom.ch.oninput()
assert.match(dom.raw.textContent,/12,023/)
assert.match(dom.raw.textContent,/4,211/)
assert.match(dom.routes.innerHTML,/mexc-ukgb/)
dom.ch.value='Direct';dom.ch.oninput()
assert.match(dom.cards.innerHTML,/696/)
dom.ch.value='KOL';dom.ch.oninput()
assert.match(dom.routes.innerHTML,/Select Direct/)
