import fs from 'node:fs'
import YAML from 'yaml'
const spec=YAML.parse(fs.readFileSync('../docs/api/openapi.yaml','utf8'))
const schemas=spec.components.schemas
for(const prop of ['kind','state','category'])delete schemas.Entry.properties[prop].enum
function expand(obj){
 if(obj?.$ref)return expand(schemas[obj.$ref.split('/').pop()])
 if(Array.isArray(obj))return obj.map(expand)
 if(obj&&typeof obj==='object')return Object.fromEntries(Object.entries(obj).map(([k,v])=>[k,expand(v)]))
 return obj
}
fs.writeFileSync('src/generated.js','// Generated from docs/api/openapi.yaml. Do not edit.\nexport default '+JSON.stringify(expand(schemas),null,2)+'\n')
