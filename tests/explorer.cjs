const assert = require("node:assert/strict")
const fs = require("node:fs")
const vm = require("node:vm")
const html = fs.readFileSync("START-HERE.html","utf8")
class Element {
    constructor(){this.dataset={};this.children=[];this.classList={toggle(){}};this.value=""}
    append(...xs){this.children.push(...xs)}
    replaceChildren(){this.children=[]}
}
const ids={}
const document={createElement:()=>new Element(),getElementById:id=>ids[id]??=new Element()}
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0],{document,innerWidth:1200})
const tag=t=>ids.tags.children.find(b=>b.textContent===t).onclick()
assert.equal(ids.list.children.length,22)
tag("RFI")
assert.equal(ids.focus.textContent,"RFI-17")
ids.neighbours.children.find(n=>n.children[1].textContent==="M-204").onclick()
assert.equal(ids.focus.textContent,"M-204")
assert.match(ids.path.textContent,/drawings.csv/)
tag("Safety")
assert.match(ids.excerpt.textContent,/DANGER/)
assert.match(ids.mark.textContent,/PDF p. 2/)
tag("All")
ids.query.value="functional test"
ids.query.oninput()
assert.equal(ids.focus.textContent,"HO-02")
assert.equal(ids.excel.href,"examples/review/ICPP-Review.xlsx")
assert.equal(ids.pdf.href,"examples/review/ICPP-Markups.pdf")
console.log("Verified evidence navigation, safety cue, search and report paths.")
