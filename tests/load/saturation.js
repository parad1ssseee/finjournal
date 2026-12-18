import smoke from './smoke.js'
export const options={scenarios:{capacity:{executor:'ramping-arrival-rate',startRate:10,timeUnit:'1s',preAllocatedVUs:20,maxVUs:60,stages:[{target:40,duration:'30s'},{target:80,duration:'30s'},{target:100,duration:'30s'}]}}}
export default smoke
