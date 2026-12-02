// @vitest-environment jsdom
import {describe,it,expect,vi} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import OvertimePage from './OvertimePage.vue'
import {api,post} from '../store'
vi.mock('../store',()=>({api:vi.fn(),post:vi.fn(),put:vi.fn()}))
describe('Outside duty overtime',()=>{
 it('accepts a total duration without time intervals and requires explicit confirmation',async()=>{
  vi.mocked(api).mockImplementation(async(url:string)=>url==='/employees'?[{id:7,name:'Test staff'}]:url==='/health'?{revision:3}:url.startsWith('/work-credit/')?{year:2028,policy:{enabled:true,minutes_per_credit:480},employees:[]}: {entries:[],summary:[]})
  vi.mocked(post).mockResolvedValue({})
  const w=mount(OvertimePage,{global:{stubs:{RouterLink:{template:'<a><slot/></a>'}}}});await flushPromises()
  await w.findAll('button').find(b=>b.text()==='Thêm nhiệm vụ')!.trigger('click')
  await w.get('[aria-label="Nội dung thêm giờ"]').setValue('Assigned task')
  await w.get('[aria-label="Số giờ"]').setValue(80)
  await w.get('[aria-label="Số phút"]').setValue(15)
  expect(w.find('input[type=time]').exists()).toBe(false)
  await w.findAll('button').find(b=>b.text()==='Lưu nháp')!.trigger('click');await flushPromises()
  expect(post).toHaveBeenCalledWith('/overtime',expect.objectContaining({minutes:4815,description:'Assigned task',revision:3}))
  expect(w.text()).toContain('Chưa tính vào cân bằng công')
  expect(w.text()).toContain('Người xác nhận chịu trách nhiệm')
  w.unmount()
 })
})
