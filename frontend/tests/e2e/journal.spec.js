import {test,expect} from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
async function demo(page){
 await page.goto('/')
 await page.getByRole('button',{name:/Открыть учебный/}).click()
 await expect(page.getByRole('heading',{name:'Операции',exact:true})).toBeVisible()
}
test('Март, фильтр, отмена и доступность',async({page})=>{
 await demo(page)
 await expect(page.getByLabel('Итоги')).toContainText('36 800')
 if(process.env.DEMO_SCREEN)await page.screenshot({path:process.env.DEMO_SCREEN,fullPage:true})
 const result=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze()
 expect(result.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])).toEqual([])
 await page.getByRole('button',{name:/Отменить Транспорт/}).click()
 await page.getByRole('button',{name:'Подтвердить отмену'}).click()
 await expect(page.getByLabel('Итоги')).toContainText('38 600')
 await page.getByRole('button',{name:'Следующий месяц'}).click()
 await expect(page.getByText('Добавить первую')).toBeVisible()
 await page.getByRole('button',{name:'Выйти'}).click()
 await expect(page.getByLabel('Логин')).toBeVisible()
})
test('Двойной ввод формы сохраняет одну трату',async({page})=>{
 await demo(page)
 await page.getByRole('button',{name:'+ Расход',exact:true}).click()
 await page.getByLabel('Сумма, ₽').fill('12,50')
 await page.getByRole('button',{name:'Сохранить'}).dblclick()
 await expect(page.getByText('4 за месяц')).toBeVisible()
 await expect(page.getByLabel('Итоги')).toContainText('8 212,50')
})
