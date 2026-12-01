// @vitest-environment jsdom
import {describe,it,expect,vi,beforeEach} from 'vitest'
import {mount,flushPromises} from '@vue/test-utils'
import BusinessSchedule from './BusinessSchedule.vue'
import {api,post} from '../store'
vi.mock('../store',()=>({api:vi.fn(),post:vi.fn()}))
beforeEach(()=>vi.clearAllMocks())
describe('Business lifecycle views',()=>{
 it('automatically validates direct V2 edits and enables saving only after they are valid',async()=>{
  vi.useFakeTimers()
  const calendar={month:{year:2028,month:1},days:[{date:'2028-01-01',day:1,weekday:5,holiday:false}],employees:[7,10].map(id=>({id,name:'Person '+id,group:'SHIFT',is_leader:true,allowed_shifts:[2]})),assignments:[{employee_id:7,day:'2028-01-01',code:'2'},{employee_id:10,day:'2028-01-01',code:'OFF'}],requests:[],locks:[],demands:[],work_credit:{'2':1,OFF:0},versions:[]}
  vi.mocked(api).mockImplementation(async(url:string)=>url.endsWith('/swaps')?[]:{lifecycle:{revision:1,v1_status:'APPROVED',approved_at:'2027-12-01'},calendar,checks:[],findings:[]})
  vi.mocked(post).mockImplementation(async(_url:string,p:any)=>({validation:{valid:p.edits.length===2,findings:[],checks:[],report:{hard_pending:[]}}}))
  const w=mount(BusinessSchedule,{props:{monthId:5,revision:2}})
  try{
   await flushPromises();await w.get('[aria-label="Loại lịch"]').setValue('V2');await flushPromises()
   await w.get('[data-employee="7"]').trigger('click');await w.get('.inline-code-editor').setValue('OFF')
   await vi.advanceTimersByTimeAsync(300);await flushPromises()
   const save=()=>w.findAll('button').find(b=>b.text().startsWith('Lưu thay đổi'))!
   expect(save().attributes('disabled')).toBeDefined()
   expect(post).toHaveBeenCalledWith('/business/months/5/swap-preview',expect.objectContaining({direct_edit:true,edits:[{employee_id:7,day:'2028-01-01',code:'OFF'}]}))
   await w.get('[data-employee="10"]').trigger('click');await w.get('.inline-code-editor').setValue('2')
   await vi.advanceTimersByTimeAsync(300);await flushPromises()
   expect(save().attributes('disabled')).toBeUndefined()
   expect(w.text()).not.toContain('Kiểm tra phương án');expect(w.find('[placeholder="Lý do đổi ca"]').exists()).toBe(false)
  }finally{w.unmount();vi.useRealTimers()}
 })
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
