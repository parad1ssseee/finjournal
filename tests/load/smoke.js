import http from 'k6/http'
import {check} from 'k6'
export const options={scenarios:{journal:{executor:'constant-arrival-rate',rate:20,timeUnit:'1s',duration:'30s',preAllocatedVUs:12,maxVUs:40}},thresholds:{http_req_duration:['p(95)<500'],http_req_failed:['rate==0'],dropped_iterations:['count==0']}}
export default function(){
 const r=http.get(__ENV.BASE_URL+'/api/v1/reports?month=2026-03',{headers:{Authorization:'Bearer '+__ENV.ACCESS}})
 check(r,{'статус 200':r=>r.status===200})
}
