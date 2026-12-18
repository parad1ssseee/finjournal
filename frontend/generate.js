import fs from 'node:fs'
import YAML from 'yaml'
const spec=YAML.parse(fs.readFileSync('../docs/lab-04/api/lab-04-openapi.yaml','utf8'))
const schemas=spec.components.schemas
for(const prop of ['kind','state','category'])delete schemas.Entry.properties[prop].enum
function expand(obj){
 if(obj?.$ref)return expand(schemas[obj.$ref.split('/').pop()])
 if(Array.isArray(obj))return obj.map(expand)
 if(obj&&typeof obj==='object')return Object.fromEntries(Object.entries(obj).map(([k,v])=>[k,expand(v)]))
 return obj
}
import Ajv from 'ajv'
import formats from 'ajv-formats'
import standalone from 'ajv/dist/standalone/index.js'
import {buildSync} from 'esbuild'
const ajv=formats(new Ajv({code:{source:true}}))
for(const [name,value] of Object.entries(expand(schemas)))ajv.addSchema(value,name)
const code=standalone.default(ajv)
const built=buildSync({stdin:{contents:code,resolveDir:process.cwd()},format:'esm',bundle:true,write:false,minify:true,legalComments:'none'})
fs.writeFileSync('src/generated.js','// Generated from docs/lab-04/api/lab-04-openapi.yaml. Do not edit.\n'+built.outputFiles[0].text)
