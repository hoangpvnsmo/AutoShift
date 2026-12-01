// @vitest-environment jsdom
import {describe,it,expect,vi} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import ReplanPanel from './ReplanPanel.vue'
import {api,post} from '../store'
vi.mock('../store',()=>({api:vi.fn(),post:vi.fn()}))
describe('REPLAN',()=>{
 it('previews without applying a revision, and declares exact effective roles',async()=>{
  vi.mocked(api).mockImplementation(async(url:string)=>url.endsWith('/revisions')?[]:url==='/jobs'?[]:{employees:[{employee_id:7,name:'Test person'}]})
  vi.mocked(post).mockResolvedValue({year:2028,source_revision:0,months:[{month:12,role:'TARGET'}],fairness_source:'V1 ledger'})
  const w=mount(ReplanPanel,{props:{planId:1,year:2028,revision:3}});await flushPromises()
  await w.findAll('button').find(b=>b.text()==='Khai báo REPLAN')!.trigger('click')
  await w.findAll('button').find(b=>b.text()==='Thêm biến động nhân sự')!.trigger('click')
  await w.get('input[type=date]').setValue('2028-12-01');await w.get('input[placeholder="Biến động dài hạn cần điều chỉnh"]').setValue('Rút một người')
  await w.findAll('button').find(b=>b.text()==='Xem phạm vi')!.trigger('click');await flushPromises()
  expect(post).toHaveBeenCalledWith('/annual-plans/1/replan-preview',expect.objectContaining({revision:3,effective_date:'2028-12-01',changes:[expect.objectContaining({employee_id:7,group:'INACTIVE',allowed_shifts:[],is_leader:false})]}))
  expect(vi.mocked(post).mock.calls.every(([url])=>!url.includes('/confirm'))).toBe(true)
  expect(w.text()).toContain('V0-R0');w.unmount()
 })
})
