import {it,expect,vi,afterEach} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import App from '../../src/App.vue'
import Boundary from '../../src/AsyncBoundary.vue'
import {cents} from '../../src/format'
import {api,logout,logged} from '../../src/api'
afterEach(()=>{logout();vi.unstubAllGlobals()})
for(const [state,p,t] of [['busy',{busy:true},'Загружаем'],['empty',{empty:true},'Добавить первую'],['error',{error:'сбой'},'сбой'],['ok',{},'готово'],['priority',{busy:true,error:'x'},'Загружаем']]){
 it(state,()=>expect(mount(Boundary,{props:p,slots:{default:'готово'}}).text()).toContain(t))
}
for(const [event,p] of [['add',{empty:true}],['retry',{error:'сбой'}]]){
 it(event,async()=>{const v=mount(Boundary,{props:p});await v.get('button').trigger('click');expect(v.emitted(event)).toHaveLength(1)})
}
for(const label of ['Сколько осталось','Логин','Пароль','Вход в журнал','Войти','Создать аккаунт','Открыть учебный пример']){
 it(label,()=>expect(mount(App).text()).toContain(label))
}
it('переключение регистрации',async()=>{const v=mount(App);await v.get('.auth .link').trigger('click');expect(v.text()).toContain('Зарегистрироваться')})
it('ошибка сети на входе',async()=>{vi.stubGlobal('fetch',vi.fn().mockRejectedValue(Error()));const v=mount(App);await v.get('form').trigger('submit');await flushPromises();expect(v.get('[role=alert]').text()).toContain('Нет соединения')})
it.each([['0,01',1],['12.34',1234],['1.234',0],['-1',0],['0',0],['999999999.99',99999999999]])('копейки %s',(a,b)=>expect(cents(a)).toBe(b))
const pair={access:'a',refresh:'b'}
const answer=(data,status=200)=>new Response(JSON.stringify(data),{status})
it('один refresh на два обращения',async()=>{
 let updates=0
 vi.stubGlobal('fetch',vi.fn(async (url,options)=>{
 if(url.endsWith('refresh')){updates++;return answer({...pair,access:'c'})}
 if(url.endsWith('sessions'))return answer(pair)
 if(options.headers.Authorization==='Bearer a')return answer({},401)
 return answer({total:0,items:[]})
 }))
 await api('sessions','Tokens','POST',{})
 await Promise.all([api('entries','History'),api('entries','History')])
 expect(updates).toBe(1)
})
it('сбой обновления сохраняет сеанс',async()=>{
 vi.stubGlobal('fetch',vi.fn().mockResolvedValueOnce(answer(pair)).mockResolvedValueOnce(answer({},401)).mockRejectedValue(Error()))
 await api('sessions','Tokens','POST',{})
 await expect(api('entries','History')).rejects.toThrow('Нет соединения')
 expect(logged()).toBe(true)
})
