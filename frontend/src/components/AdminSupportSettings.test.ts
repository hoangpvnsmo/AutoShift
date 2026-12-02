// @vitest-environment jsdom
import {describe,it,expect,vi,beforeEach} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import AdminSupportSettings from './AdminSupportSettings.vue'
import {api,put,post} from '../store'
vi.mock('../store',()=>({api:vi.fn(),post:vi.fn(),put:vi.fn()}))
const view=()=>({revision:9,employees:[{employee_id:19,name:'Admin A',is_admin:true,default_allowed:true,effective_allowed:true}],exceptions:[{id:3,employee_id:19,valid_from:'2028-04-01',valid_until:'2028-05-31',allowed:true}],warnings:[{employee_id:19,name:'Admin A',day:'2028-04-03',code:'2',kind:'V2',month_id:1,approved:true}]})
beforeEach(()=>{vi.clearAllMocks();vi.mocked(api).mockImplementation(async()=>view());vi.mocked(put).mockResolvedValue({affected_months:[]});vi.mocked(post).mockResolvedValue({affected_months:[]})})
describe('Dated ADMIN support',()=>{
 it('disables the next edit until the saved configuration finishes reloading',async()=>{
  let finish:(v:any)=>void=()=>{}
  vi.mocked(api).mockResolvedValueOnce(view()).mockImplementationOnce(()=>new Promise(resolve=>{finish=resolve}))
  const w=mount(AdminSupportSettings,{props:{year:2028,month:4}});await flushPromises()
  await w.get('[aria-label="Hỗ trợ mặc định Admin A"]').setValue(false)
  await w.get('[aria-label="Lưu mặc định Admin A"]').trigger('click');await flushPromises()
  expect((w.get('[aria-label="Hỗ trợ mặc định Admin A"]').element as HTMLInputElement).disabled).toBe(true)
  finish(view());await flushPromises()
  expect((w.get('[aria-label="Hỗ trợ mặc định Admin A"]').element as HTMLInputElement).disabled).toBe(false)
  w.unmount()
 })
 it('saves a default independently and displays protected schedule warnings',async()=>{
  const w=mount(AdminSupportSettings,{props:{year:2028,month:4}});await flushPromises()
  await w.get('[aria-label="Hỗ trợ mặc định Admin A"]').setValue(false)
  await w.get('[aria-label="Lưu mặc định Admin A"]').trigger('click');await flushPromises()
  expect(put).toHaveBeenCalledWith('/employees/19/admin-support',{revision:9,allowed:false})
  expect(w.text()).toContain('không tự sửa V1 đã phê duyệt hoặc V2')
  expect(w.emitted('refresh')).toHaveLength(1);w.unmount()
 })
 it('submits one inclusive April-May exception rather than monthly copies',async()=>{
  const w=mount(AdminSupportSettings,{props:{year:2028,month:4}});await flushPromises()
  await w.findAll('button').find(b=>b.text()==='Thêm ngoại lệ')!.trigger('click')
  await w.get('[aria-label="Bắt đầu ngoại lệ"]').setValue('2028-04-01')
  await w.get('[aria-label="Kết thúc ngoại lệ"]').setValue('2028-05-31')
  await w.findAll('button').find(b=>b.text()==='Lưu ngoại lệ')!.trigger('click');await flushPromises()
  expect(post).toHaveBeenCalledTimes(1)
  expect(post).toHaveBeenCalledWith('/admin-support/exceptions',{revision:9,employee_id:19,valid_from:'2028-04-01',valid_until:'2028-05-31',allowed:true})
  w.unmount()
 })
 it('checks the chosen day and removes only the selected exception',async()=>{
  const w=mount(AdminSupportSettings,{props:{year:2028,month:4}});await flushPromises()
  await w.get('[aria-label="Ngày xem quyền hỗ trợ"]').setValue('2028-06-01');await flushPromises()
  expect(api).toHaveBeenCalledWith('/admin-support?day=2028-06-01')
  await w.findAll('button').find(b=>b.text()==='Xóa ngoại lệ')!.trigger('click');await flushPromises()
  expect(api).toHaveBeenCalledWith('/admin-support/exceptions/3',{method:'DELETE',body:JSON.stringify({revision:9})})
  w.unmount()
 })
})
