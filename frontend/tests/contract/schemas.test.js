import {it,expect} from 'vitest'
import {validate} from '../../src/api'
const record={id:1,state:'later',category:'Новая',day:'2026-03-10',kind:'expense',amount:120}
it('новое состояние не ломает список',()=>expect(validate('History',{items:[record],total:1}).total).toBe(1))
it('переименованная сумма отклоняется',()=>{const {amount,...rest}=record;expect(()=>validate('Entry',{...rest,value:amount})).toThrow('контрактом')})
