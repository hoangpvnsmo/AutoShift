// @vitest-environment jsdom
import {describe,it,expect,vi,beforeEach} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import BusinessSchedule from './BusinessSchedule.vue'
import {api} from '../store'
vi.mock('../store',()=>({api:vi.fn(),post:vi.fn()}))
beforeEach(()=>vi.clearAllMocks())
describe('Business lifecycle views',()=>{
 it('ignores an older calendar response after switching version',async()=>{
  let resolveOld!:(value:any)=>void
  const old=new Promise(resolve=>{resolveOld=resolve})
  vi.mocked(api).mockImplementation(async(url:string)=>url.endsWith('/swaps')?[]:url.includes('kind=V0')?old:{lifecycle:{revision:8,v1_status:'APPROVED',approved_by:'LATEST'},calendar:null})
  const w=mount(BusinessSchedule,{props:{monthId:5,revision:1}})
  await w.get('select').setValue('V2');await flushPromises()
  expect(w.text()).toContain('revision 8')
  resolveOld({lifecycle:{revision:0,v1_status:'DRAFT'},calendar:null});await flushPromises()
  expect(w.text()).toContain('revision 8')
  expect(w.text()).not.toContain('revision 0')
 })
 it('offers exactly V0 V1 V2 and explains unknown legacy approval',async()=>{
  vi.mocked(api).mockImplementation(async(url:string)=>url.endsWith('/swaps')?[]:{lifecycle:{revision:0,v1_status:'DRAFT'},calendar:null})
  const w=mount(BusinessSchedule,{props:{monthId:5,revision:1}});await flushPromises()
  expect(w.findAll('option').map(x=>x.element.value)).toEqual(['V0','V1','V2'])
  expect(w.text()).toContain('Không suy đoán phê duyệt')
  expect(w.text()).toContain('chưa có đăng nhập')
  await w.get('select').setValue('V2');await flushPromises()
  expect(api).toHaveBeenCalledWith('/business/months/5?kind=V2')
  expect(w.text()).not.toContain('Xác nhận đổi ca và lưu CSDL')
 })
})
