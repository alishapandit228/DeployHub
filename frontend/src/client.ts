import axios from 'axios'
export const api=axios.create({baseURL:'/api/v1',timeout:45000})
let refreshing:Promise<unknown>|undefined
api.interceptors.response.use(r=>r,async err=>{
  const cfg=err.config
  if(err.response?.status===401 && cfg && !cfg.once && !['/refresh','/login','/register'].includes(cfg.url)){
    cfg.once=true
    refreshing ??= axios.post('/api/v1/refresh').finally(()=>{refreshing=undefined})
    await refreshing
    return api(cfg)
  }
  throw err
})
export const get=async <T,>(url:string):Promise<T>=>(await api.get<T>(url)).data
export function message(e:unknown){
  if(axios.isAxiosError(e)){const detail=e.response?.data?.detail
    if(typeof detail==='string')return detail
    if(Array.isArray(detail))return detail.map(d=>d.loc.slice(1).join('.')+' '+d.msg).join(', ')
  }
  return e instanceof Error?e.message:'Operation failed'
}
export type User={id:number,email:string,admin:boolean}
export type Config={root:string,port:number,health:string,cpu:number,memory:number,start_command:string,build_command:string,automatic:boolean}
export type Project={id:number,slug:string,source:string,branch:string,config:Config,env_keys:string[],live:number|null,url:string|null,suspended:boolean}
export type Deployment={id:number,state:string,commit:string|null,created:string,finished:string|null,framework:string|null,container:string|null}
