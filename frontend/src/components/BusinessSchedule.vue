<script setup lang="ts">
import {computed,ref,watch} from 'vue'
import {api,post} from '../store'
import ScheduleGrid from './ScheduleGrid.vue'
import type {Code,Employee,Day} from '../types'
const props=defineProps<{monthId:number;revision:number;technicalVersion?:string}>()
const emit=defineEmits<{refresh:[];repair:[baseline?:string]}>()
const kind=ref('V0'),view=ref<any>(),error=ref(''),message=ref(''),busy=ref(false),actor=ref(''),consent=ref(false),reason=ref('')
const panelRef=ref<HTMLElement>()
const stamp=(value:string)=>value?new Date(value).toLocaleString('vi-VN',{timeZone:'Asia/Bangkok'}):''
function focusFinding(f:any){
 const id=f.employee_id??view.value.calendar.employees.find((e:any)=>codes.value[`${e.id}|${f.day}`]===String(f.shift))?.id
 const target=panelRef.value?.querySelector<HTMLElement>(`[data-employee="${id}"][data-day="${f.day}"]`)
 target?.scrollIntoView({block:'center',inline:'center'});target?.focus()
}
const selecting=ref(false),selected=ref<{employee:Employee;day:Day}[]>([]),preview=ref<any>(),history=ref<any[]>([]),year=ref<any>(),metric=ref('total_shifts'),showYear=ref(false)
const names:Record<string,string>={total_shifts:'Tổng ca',work:'Tổng công',shift_1:'Ca đêm',shift_2:'Ca sáng',shift_3:'Ca chiều',weekend:'Ca cuối tuần',holiday:'Ca lễ',overtime:'Công vượt',full_weekends:'Cuối tuần nghỉ trọn',admin_support:'Huy động HC'}
const codes=computed<Record<string,Code>>(()=>Object.fromEntries((view.value?.calendar?.assignments??[]).map((a:any)=>[`${a.employee_id}|${a.day}`,a.code])))
const edits=computed(()=>{
 const out:Record<string,Code>={};if(selected.value.length!==2)return out
 const [a,b]=selected.value;if(a.employee.id===b.employee.id)return out
 for(const d of new Set([a.day.date,b.day.date])){
  out[`${a.employee.id}|${d}`]=codes.value[`${b.employee.id}|${d}`]
  out[`${b.employee.id}|${d}`]=codes.value[`${a.employee.id}|${d}`]
 }return out
})
const changed=computed(()=>new Set(selected.value.map(x=>`${x.employee.id}|${x.day.date}`)))
const changes=computed(()=>Object.entries(edits.value).filter(([k,c])=>codes.value[k]!==c).map(([key,code])=>{const [i,day]=key.split('|');return {employee_id:Number(i),day,code,before:codes.value[key]}}))
async function run(fn:()=>Promise<void>){busy.value=true;error.value='';try{await fn()}catch(e){error.value=String(e)}finally{busy.value=false}}
let loadGeneration=0
async function load(){
 const generation=++loadGeneration,month=props.monthId,type=kind.value
 const [calendar,logs]=await Promise.all([api(`/business/months/${month}?kind=${type}`),api(`/business/months/${month}/swaps`)])
 if(generation!==loadGeneration)return
 view.value=calendar;history.value=logs;preview.value=undefined;selected.value=[];consent.value=false
}
watch(()=>[props.monthId,props.revision,kind.value],()=>run(load),{immediate:true})
watch([actor,consent,reason],()=>preview.value=undefined)
function cell(employee:Employee,day:Day){if(!selecting.value)return;if(selected.value.length===2)selected.value=[];selected.value.push({employee,day});preview.value=undefined;consent.value=false}
function payload(){return {revision:props.revision,operational_revision:view.value.lifecycle.revision,actor:actor.value,consent:consent.value?[...new Set(changes.value.map(x=>x.employee_id))]:[],reason:reason.value,edits:changes.value.map(({employee_id,day,code})=>({employee_id,day,code}))}}
async function check(){await run(async()=>{preview.value=await post(`/business/months/${props.monthId}/swap-preview`,payload())})}
async function save(){await run(async()=>{await post(`/business/months/${props.monthId}/swap`,payload());message.value='Đã lưu đổi ca vào CSDL.';await load();emit('refresh')})}
async function approve(){await run(async()=>{await post(`/business/months/${props.monthId}/approve`,{revision:props.revision,actor:actor.value});kind.value='V2';message.value='Đã phê duyệt V1 và khởi tạo V2.';await load();emit('refresh')})}
async function adopt(){await run(async()=>{await post(`/business/months/${props.monthId}/draft`,{revision:props.revision,version_id:props.technicalVersion});kind.value='V1';await load();emit('refresh')})}
async function undo(log:any){await run(async()=>{
 for(const c of log.changes)if(codes.value[`${c.employee_id}|${c.day}`]!==c.after)throw new Error('Ô đã đổi tiếp sau giao dịch này. Cần chọn phương án hoàn tác mới.')
 const p={...payload(),reason:`Hoàn tác ${log.id}`,consent:consent.value?[...new Set(log.changes.map((c:any)=>c.employee_id))]:[],edits:log.changes.map((c:any)=>({employee_id:c.employee_id,day:c.day,code:c.before}))}
 const result:any=await post(`/business/months/${props.monthId}/swap-preview`,p)
 if(!result.validation.valid)throw new Error('Không thể hoàn tác: '+JSON.stringify(result.validation))
 await post(`/business/months/${props.monthId}/swap`,p);message.value='Đã lưu hoàn tác được kiểm tra lại.';await load();emit('refresh')
})}
async function stats(){await run(async()=>{year.value=await api(`/business/years/${view.value.calendar.month.year}`);showYear.value=true})}
</script>
<template>
<section ref="panelRef" class="page-content business-panel" aria-label="Lịch nghiệp vụ V0 V1 V2">
 <div class="toolbar-row"><strong>Lịch nghiệp vụ</strong><label>Loại lịch <select v-model="kind"><option value="V0">V0 · Kế hoạch năm</option><option value="V1">V1 · Lịch chính thức</option><option value="V2">V2 · Lịch trực hiện hành</option></select></label><button @click="run(load)" :disabled="busy">Kiểm tra / tải lại</button><button v-if="view?.calendar" @click="stats">Thống kê năm</button></div>
 <p class="notice">Chế độ nội bộ localhost. Tên người thực hiện và đồng thuận được khai báo; chưa có đăng nhập, phân quyền nhiều người dùng.</p>
 <p v-if="view?.lifecycle.approved_history_gaps?.length" class="notice">Thiếu V1 đã phê duyệt ở các tháng {{view.lifecycle.approved_history_gaps.join(', ')}}. Các tháng này chưa được tính là lịch sử công bằng chính thức.</p>
 <p v-if="view?.lifecycle">V1: {{view.lifecycle.v1_status}} · V2 revision {{view.lifecycle.revision}} · {{stamp(view.lifecycle.updated_at)}} <span v-if="view.lifecycle.approved_at"> · Duyệt bởi {{view.lifecycle.approved_by}} lúc {{stamp(view.lifecycle.approved_at)}}</span><strong v-if="view.lifecycle.boundary_dirty"> · Cần kiểm tra lại biên tháng</strong></p>
 <p v-if="error" role="alert" class="error-banner">{{error}}</p><p v-if="message" role="status">{{message}}</p>
 <div v-if="!view?.lifecycle.approved_at" class="toolbar-row"><button @click="emit('repair',view.lifecycle.v1_id||view.lifecycle.v0_id)">Lập V1 / REPAIR</button><button v-if="technicalVersion" @click="adopt">Chọn bản nháp đang xem làm V1</button><label>Người phê duyệt <input v-model="actor" placeholder="Họ tên"/></label><button v-if="kind==='V1'&&view?.calendar" @click="approve" :disabled="busy||!actor.trim()">Phê duyệt V1 và tạo V2</button></div>
 <template v-if="view?.calendar">
 <div v-if="kind==='V2'" class="toolbar-row"><button @click="selecting=!selecting;selected=[];preview=undefined">{{selecting?'Hủy chọn':'Đổi ca'}}</button><label>Người thực hiện <input v-model="actor"/></label><input v-model="reason" placeholder="Lý do đổi ca"/><label><input type="checkbox" v-model="consent"/> Các nhân sự liên quan đã đồng thuận</label></div>
 <p v-if="selecting">Chọn ô của hai nhân sự. Cùng ngày: đổi hai ca. Khác ngày: trao đổi phân công của cả hai người ở cả hai ngày (4 ô). Luôn kiểm tra toàn bộ lịch trước khi lưu.</p>
 <ScheduleGrid :data="view.calendar" :overlay="!view.lifecycle.approved_at" group="" search="" :edits="preview?edits:{}" :changed="changed" :business-checks="preview?.validation.checks??view.checks" :metrics="view.metrics" @cell="cell"/>
 <div v-if="changes.length" class="swap-preview"><h3>Phương án trước / sau</h3><table class="data-table"><tbody><tr v-for="c in changes" :key="`${c.employee_id}|${c.day}`"><td>{{view.calendar.employees.find((e:any)=>e.id===c.employee_id)?.name}}</td><td>{{c.day}}</td><td>{{c.before}} → {{c.code}}</td></tr></tbody></table><button @click="check" :disabled="busy||!consent||!actor.trim()">Kiểm tra phương án</button><button v-if="preview?.validation.valid" @click="save" :disabled="busy">Xác nhận đổi ca và lưu CSDL</button><p v-if="preview">{{preview.validation.valid?'Phương án hợp lệ':'Không được lưu: vi phạm hoặc chưa kiểm tra đủ hard rules'}}</p><pre v-if="preview&&!preview.validation.valid">{{JSON.stringify(preview.validation,null,2)}}</pre></div>
 <details><summary>Chi tiết lỗi Validator ({{view.findings?.length??0}})</summary><button v-for="(f,i) in view.findings" :key="i" @click="focusFinding(f)">{{f.rule_id}} · {{f.day}} · ID {{f.employee_id}} · {{f.message}}</button></details>
 <a :href="`/api/business/months/${monthId}/export?kind=${kind}`" class="download-button">Xuất Excel {{kind}}</a>
 <details v-if="kind==='V2'"><summary>Lịch sử đổi ca ({{history.length}})</summary><table class="data-table"><tbody><tr v-for="log in history" :key="log.id"><td>{{stamp(log.created_at)}}</td><td>{{log.actor}}</td><td>{{log.before_revision}} → {{log.after_revision}}</td><td>{{log.reason}}<pre>{{JSON.stringify(log.changes,null,2)}}</pre></td><td><button @click="undo(log)" :disabled="busy||!actor.trim()||!consent">Hoàn tác và lưu (kiểm tra lại)</button></td></tr></tbody></table></details>
 </template><p v-else>Chưa có {{kind}}. V0 được tạo sau khi duyệt kế hoạch năm; V1 từ REPAIR; V2 được tạo khi phê duyệt V1. Không suy đoán phê duyệt từ dữ liệu cũ.</p>
 <section v-if="showYear&&year"><h3>Công bằng năm {{year.year}}</h3><p>{{year.source}}</p><p>Tháng chưa duyệt: {{year.unapproved_months.join(', ')}} · Chưa có tháng trong hệ thống: {{year.missing_calendar_months.join(', ')}}</p><select v-model="metric"><option v-for="(label,key) in names" :value="key" :key="key">{{label}}</option></select><table class="data-table"><thead><tr><th>Nhân sự</th><th>V0 cả năm</th><th>V1 đã duyệt</th><th>V0 chưa duyệt</th><th>Dự báo năm</th><th>Lệch TB nhóm tương đương</th></tr></thead><tbody><tr v-for="e in year.employees" :key="e.employee_id"><td>{{e.name}} · {{e.group}}</td><td>{{e.plan[metric]??0}}</td><td>{{e.approved[metric]??0}}</td><td>{{e.future[metric]??0}}</td><td>{{e.forecast[metric]??0}}</td><td>{{e.deviation[metric]?.toFixed(2)}}</td></tr></tbody></table><p v-for="(g,key) in year.groups" :key="key">Nhóm {{key}} · Min {{g[metric]?.min}} · Max {{g[metric]?.max}} · TB {{g[metric]?.mean.toFixed(2)}} · Chênh {{g[metric]?.gap}}</p></section>
</section>
</template>
<style scoped>
select,input,button{font:inherit;padding:7px;border:1px solid #cbd5e1;border-radius:5px}button{cursor:pointer}button:disabled{opacity:.5;cursor:default}pre{max-height:320px;overflow:auto;white-space:pre-wrap}.toolbar-row{flex-wrap:wrap;gap:10px;margin:12px 0}.business-panel{margin-bottom:20px}.swap-preview{background:#f1f5f9;padding:14px}
</style>
