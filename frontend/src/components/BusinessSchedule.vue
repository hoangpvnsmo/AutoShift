<script setup lang="ts">
import {computed,onUnmounted,ref,watch} from 'vue'
import {api,post} from '../store'
import ScheduleGrid from './ScheduleGrid.vue'
import WorkCreditTable from './WorkCreditTable.vue'
import type {Code,Employee,Day} from '../types'
const props=defineProps<{monthId:number;revision:number;technicalVersion?:string}>()
const emit=defineEmits<{refresh:[];repair:[baseline?:string];request:[employeeId:number,day:string]}>()
const kind=ref('V0'),view=ref<any>(),error=ref(''),message=ref(''),busy=ref(false),actor=ref('')
const panelRef=ref<HTMLElement>()
const stamp=(value:string)=>value?new Date(value).toLocaleString('vi-VN',{timeZone:'Asia/Bangkok'}):''
function focusFinding(f:any){
 const id=f.employee_id??view.value.calendar.employees.find((e:any)=>codes.value[`${e.id}|${f.day}`]===String(f.shift))?.id
 const target=panelRef.value?.querySelector<HTMLElement>(`[data-employee="${id}"][data-day="${f.day}"]`)
 target?.scrollIntoView({block:'center',inline:'center'});target?.focus()
}
const edits=ref<Record<string,Code>>({}),editor=ref<{employeeId:number;day:string}>(),preview=ref<any>(),checking=ref(false),history=ref<any[]>([]),year=ref<any>(),metric=ref('total_shifts'),showYear=ref(false)
const approvalOpen=ref(false),historyOpen=ref(false),group=ref(''),search=ref(''),overlay=ref(true),detailedStats=ref(false)
const publishedView=ref(false)
const reopenPreview=ref<any>()
watch(()=>props.monthId,()=>{reopenPreview.value=undefined})
async function startRepair(){
 if(view.value.lifecycle.approved_at){await run(async()=>{reopenPreview.value=await api(`/business/months/${props.monthId}/reopen-preview`)});return}
 publishedView.value=false;emit('repair',view.value.lifecycle.repair_baseline_id||view.value.lifecycle.v1_id||view.value.lifecycle.v0_id)
}
async function confirmReopen(){await run(async()=>{
 const result=await post(`/business/months/${props.monthId}/reopen`,reopenPreview.value)
 reopenPreview.value=undefined;kind.value='V1';publishedView.value=false
 message.value='Đã mở lại V1 từ bản chốt gần nhất. Chạy REPAIR rồi chốt lại để thay toàn bộ V2.'
 await load();emit('repair',result.draft_version_id)
})}
const draftAvailable=computed(()=>view.value?.calendar?.versions?.some((v:any)=>v.id===props.technicalVersion&&v.status==='DRAFT'))
watch(kind,()=>{edits.value={};editor.value=undefined;approvalOpen.value=false;historyOpen.value=false;publishedView.value=false})
const names:Record<string,string>={total_shifts:'Tổng ca',work:'Tổng công',shift_1:'Ca đêm',shift_2:'Ca sáng',shift_3:'Ca chiều',weekend:'Ca cuối tuần',holiday:'Ca lễ',overtime:'Công vượt',full_weekends:'Cuối tuần nghỉ trọn',admin_support:'Huy động HC'}
const codes=computed<Record<string,Code>>(()=>Object.fromEntries((view.value?.calendar?.assignments??[]).map((a:any)=>[`${a.employee_id}|${a.day}`,a.code])))
const changed=computed(()=>new Set(Object.keys(edits.value)))
const changes=computed(()=>Object.entries(edits.value).filter(([k,c])=>codes.value[k]!==c).map(([key,code])=>{const [i,day]=key.split('|');return {employee_id:Number(i),day,code,before:codes.value[key]}}))
let pendingActions=0
async function run(fn:()=>Promise<void>){pendingActions++;busy.value=true;error.value='';try{await fn()}catch(e){error.value=String(e)}finally{pendingActions--;busy.value=pendingActions>0}}
let loadGeneration=0
async function load(){
 const generation=++loadGeneration,month=props.monthId,type=kind.value
 const published=type==='V1'&&publishedView.value?'&published=true':''
 const [calendar,logs]=await Promise.all([api(`/business/months/${month}?kind=${type}${published}${detailedStats.value?'&include_year=true':''}`),api(`/business/months/${month}/swaps`)])
 if(generation!==loadGeneration)return
 view.value=calendar;history.value=logs;preview.value=undefined;edits.value={};editor.value=undefined
}
watch(()=>[props.monthId,props.revision,props.technicalVersion,kind.value,publishedView.value],()=>run(load),{immediate:true})
watch(detailedStats,async enabled=>{
 if(!enabled||!view.value?.calendar||view.value.year_metrics_loaded)return
 const generation=loadGeneration,month=props.monthId,type=kind.value
 await run(async()=>{
  const result=await api(`/business/months/${month}?kind=${type}&published=${publishedView.value}&include_year=true`)
  if(generation!==loadGeneration||month!==props.monthId||type!==kind.value)return
  view.value.metrics=result.metrics;view.value.year_metrics_loaded=true
 })
})
function cell(employee:Employee,day:Day){
 if(kind.value==='V2'&&view.value?.lifecycle.approved_at){
  if(busy.value)return
  editor.value={employeeId:employee.id,day:day.date};return
 }
 if(view.value&&!view.value.lifecycle.approved_at&&kind.value!=='V2'&&!publishedView.value)emit('request',employee.id,day.date)
}
function changeCode(employee:Employee,day:Day,code:Code){
 if(kind.value!=='V2'||busy.value)return
 const key=`${employee.id}|${day.date}`,next={...edits.value}
 if(code===codes.value[key])delete next[key];else next[key]=code
 edits.value=next;editor.value=undefined
}
function payload(){return {revision:props.revision,operational_revision:view.value.lifecycle.revision,direct_edit:true,edits:changes.value.map(({employee_id,day,code})=>({employee_id,day,code}))}}
let validationGeneration=0,validationTimer:ReturnType<typeof setTimeout>|undefined
function scheduleValidation(){
 const generation=++validationGeneration
 clearTimeout(validationTimer);preview.value=undefined;error.value=''
 if(!changes.value.length||kind.value!=='V2'){checking.value=false;return}
 checking.value=true
 const body=payload(),month=props.monthId
 validationTimer=setTimeout(async()=>{
  try{const result=await post(`/business/months/${month}/swap-preview`,body);if(generation===validationGeneration)preview.value=result}
  catch(e){if(generation===validationGeneration)error.value=String(e)}
  finally{if(generation===validationGeneration)checking.value=false}
 },250)
}
watch(changes,scheduleValidation,{deep:true,flush:'sync'})
onUnmounted(()=>{clearTimeout(validationTimer);validationGeneration++})
function discard(){edits.value={};editor.value=undefined;preview.value=undefined;error.value=''}
async function save(){if(checking.value||!preview.value?.validation.valid||!changes.value.length)return;await run(async()=>{await post(`/business/months/${props.monthId}/swap`,payload());message.value='Đã lưu đổi ca vào CSDL.';await load();emit('refresh')})}
async function publishPreliminary(){await run(async()=>{await post(`/business/months/${props.monthId}/publish-preliminary`,{revision:props.revision});publishedView.value=true;message.value='Đã công bố V1 dự kiến để tham khảo. V1 vẫn được REPAIR; chưa tạo V2.';await load()})}
async function approve(){await run(async()=>{await post(`/business/months/${props.monthId}/approve`,{revision:props.revision,actor:actor.value});kind.value='V2';message.value='Đã chốt V1 và khởi tạo V2.';await load();emit('refresh')})}
async function adopt(){await run(async()=>{await post(`/business/months/${props.monthId}/draft`,{revision:props.revision,version_id:props.technicalVersion});kind.value='V1';await load();emit('refresh')})}
async function undo(log:any){await run(async()=>{
 if(log.archived)throw new Error('Giao dịch thuộc V2 trước lần mở lại V1; chỉ giữ để tra cứu.')
 for(const c of log.changes)if(codes.value[`${c.employee_id}|${c.day}`]!==c.after)throw new Error('Ô đã đổi tiếp sau giao dịch này. Cần chọn phương án hoàn tác mới.')
 const p={...payload(),reason:`Hoàn tác ${log.id}`,edits:log.changes.map((c:any)=>({employee_id:c.employee_id,day:c.day,code:c.before}))}
 const result:any=await post(`/business/months/${props.monthId}/swap-preview`,p)
 if(!result.validation.valid)throw new Error('Không thể hoàn tác: '+JSON.stringify(result.validation))
 await post(`/business/months/${props.monthId}/swap`,p);message.value='Đã lưu hoàn tác được kiểm tra lại.';await load();emit('refresh')
})}
async function stats(){await run(async()=>{year.value=await api(`/business/years/${view.value.calendar.month.year}`);showYear.value=true})}
</script>
<template>
<section ref="panelRef" class="business-panel" aria-label="Lịch nghiệp vụ V0 V1 V2" :aria-busy="busy">
 <header class="bs-toolbar">
  <div class="bs-heading"><strong>LỊCH TRỰC <span v-if="view?.calendar">· {{String(view.calendar.month.month).padStart(2,'0')}}/{{view.calendar.month.year}}</span></strong>
   <select v-model="kind" aria-label="Loại lịch" class="bs-version"><option value="V0">V0 · Kế hoạch năm</option><option value="V1">V1 · Lịch tháng</option><option value="V2">V2 · Lịch trực hiện hành</option></select>
   <span class="bs-status" :class="{'is-approved':view?.lifecycle.approved_at}" :title="view?.lifecycle.approved_at?'V1 chốt bởi '+view.lifecycle.approved_by:'Công bố dự kiến vẫn cho phép REPAIR, chỉ chốt mới tạo V2'">{{kind==='V0'?'Kế hoạch':kind==='V2'&&view?.lifecycle.approved_at?'Đang áp dụng':view?.lifecycle.approved_at?'Đã chốt':publishedView||view?.lifecycle.v1_status==='PRELIMINARY'?'Dự kiến · Chưa chốt':'Đang lập'}}</span>
  </div>
  <div class="bs-actions">
   <button class="bs-button" @click="run(load)" :disabled="busy" title="Tải dữ liệu mới nhất">{{kind==='V2'?'Tải lại':'Kiểm tra'}}</button>
   <button v-if="view?.calendar" class="bs-button" @click="stats">Thống kê năm</button>
   <a v-if="view?.calendar" :href="`/api/business/months/${monthId}/export?kind=${kind}${kind==='V1'&&publishedView?'&published=true':''}`" class="bs-button" :aria-label="`Xuất Excel ${kind}`">Xuất Excel</a>
   <button v-if="view" class="bs-button bs-primary" :disabled="busy" @click="startRepair">Lập V1 / REPAIR</button>
   <button v-if="kind==='V1'&&view?.calendar&&!view.lifecycle.approved_at&&!publishedView" class="bs-button" @click="publishPreliminary" :disabled="busy">{{view.lifecycle.preliminary_publication?'Công bố lại dự kiến':'Công bố dự kiến'}}</button>
   <button v-if="kind==='V1'&&view?.calendar&&!view.lifecycle.approved_at&&(!publishedView||!view.lifecycle.preliminary_outdated)" class="bs-button bs-primary" @click="approvalOpen=!approvalOpen" :aria-expanded="approvalOpen">Chốt V1</button>
   <template v-if="kind==='V2'&&changes.length"><button class="bs-button" @click="discard" :disabled="busy">Hủy thay đổi</button><button class="bs-button bs-primary" @click="save" :disabled="busy||checking||!preview?.validation.valid">Lưu thay đổi ({{changes.length}})</button></template>
  </div>
 </header>
 <div v-if="view?.calendar" class="bs-filters">
  <select v-if="kind==='V1'&&view.lifecycle.preliminary_publication" v-model="publishedView" aria-label="Bản V1 đang xem" style="width:185px"><option :value="false">V1 đang lập</option><option :value="true">V1 đã công bố dự kiến</option></select>
  <select v-model="group" aria-label="Lọc nhóm nhân sự"><option value="">Tất cả nhóm</option><option value="SHIFT">Nhân sự đi ca</option><option value="ADMIN">Hành chính</option></select>
  <input v-model="search" class="bs-search" aria-label="Tìm nhân sự" placeholder="Tìm ID, họ tên…" type="search"/>
  <label v-if="!view.lifecycle.approved_at&&!publishedView" class="bs-check"><input type="checkbox" v-model="overlay"/> Hiện yêu cầu</label>
  <label class="bs-check"><input type="checkbox" v-model="detailedStats"/> Thống kê chi tiết</label>
  <span class="bs-legend"><span class="code-1">1 · Đêm</span><span class="code-2">2 · Sáng</span><span class="code-3">3 · Chiều</span><span>Trống = OFF</span></span>
 </div>
 <div v-if="approvalOpen" class="bs-inline-form">
  <label>Người phê duyệt <input v-model="actor" placeholder="Họ tên"/></label>
  <span>{{view?.lifecycle.reopened?'Chốt lại sẽ thay toàn bộ V2, bỏ các đổi ca của V2 cũ.':'Chốt chính thức sẽ khóa V1 và tạo V2 để anh em đổi ca.'}}</span>
  <button class="bs-button bs-primary" @click="approve" :disabled="busy||!actor.trim()">Chốt V1 và tạo V2</button>
  <button class="bs-button bs-quiet" @click="approvalOpen=false">Hủy</button>
 </div>
 <p v-if="view?.lifecycle.reopened" class="bs-alert">V1 đang lập lại; V2 tạm ngưng đổi ca. Chốt lại sẽ thay toàn bộ V2. Lịch cũ và nhật ký được giữ để tra cứu.</p>
 <p v-if="kind==='V2'&&view?.calendar" class="bs-edit-hint">Bấm ô để sửa ca trực tiếp. Sửa đủ các ô của người đổi và người nhận; hệ thống tự kiểm tra. Hợp lệ mới lưu được.</p>
 <p v-if="kind==='V1'&&view?.lifecycle.preliminary_publication&&!view.lifecycle.approved_at" class="bs-edit-hint">Bản dự kiến công bố {{stamp(view.lifecycle.preliminary_publication.published_at)}} · Chưa chốt, chưa mở V2.<span v-if="view.lifecycle.preliminary_outdated"> Có đầu vào hoặc bản lập mới chưa công bố lại.</span> Bạn vẫn có thể REPAIR trước khi chốt.</p>
 <p v-if="error" role="alert" class="bs-alert is-error">{{error}}</p><p v-if="message" role="status" class="bs-alert is-success">{{message}}<button class="bs-dismiss" aria-label="Đóng thông báo" @click="message=''">×</button></p>
 <p v-if="view?.lifecycle.boundary_dirty" class="bs-alert">Biên tháng đã thay đổi. Cần kiểm tra lại trước khi phê duyệt.</p>
 <template v-if="view?.calendar">
  <ScheduleGrid :data="view.calendar" :overlay="overlay&&!view.lifecycle.approved_at&&!publishedView" :group="group" :search="search" :edits="edits" :editor="kind==='V2'?editor:undefined" :changed="changed" :business-checks="preview?.validation.checks??view.checks" :metrics="detailedStats?(preview?.validation.metrics??view.metrics):undefined" @cell="cell" @code="changeCode"/>
  <div v-if="changes.length" class="bs-preview">
   <div class="bs-preview-heading" role="status"><strong>{{changes.length}} ô thay đổi · {{checking?'Đang tự kiểm tra…':preview?.validation.valid?'Hợp lệ, có thể lưu':'Chưa hợp lệ'}}</strong><span v-if="!checking&&preview?.validation.valid" class="bs-hint">Bấm “Lưu thay đổi” để cập nhật toàn bộ ô cùng lúc.</span></div>
   <div class="bs-change-list"><span v-for="c in changes" :key="`${c.employee_id}|${c.day}`"><strong>{{view.calendar.employees.find((e:any)=>e.id===c.employee_id)?.name}}</strong> · {{c.day}} <b class="bs-code-before">{{c.before}}</b><span aria-hidden="true">→</span><b :class="'bs-code-after code-'+c.code">{{c.code}}</b></span></div>
   <p v-if="preview&&!preview.validation.valid" class="bs-hint bs-invalid">Sửa thêm các ô liên quan theo lỗi bên dưới. Những thay đổi này chưa được lưu vào lịch.</p>
   <div v-if="preview&&!preview.validation.valid" class="bs-findings"><p v-for="(f,i) in preview.validation.findings" :key="i">{{f.rule_id}} · {{f.day}} · {{f.message}}</p><p v-if="preview.validation.boundary_error">{{preview.validation.boundary_error}}</p><p v-if="preview.validation.report.hard_pending?.length">Chưa đủ dữ liệu kiểm tra: {{preview.validation.report.hard_pending.join(', ')}}</p></div>
  </div>
  <footer class="bs-footer"><span>{{view.calendar.employees.length}} nhân sự <span v-if="group||search">· Đang lọc</span> · {{view.findings?.length??0}} lỗi cứng</span><span v-if="view.lifecycle.approved_history_gaps?.length" class="bs-missing" :title="'Thiếu V1 đã duyệt: tháng '+view.lifecycle.approved_history_gaps.join(', ')">{{view.lifecycle.approved_history_gaps.length}} tháng chưa duyệt</span><span v-if="view.lifecycle.disabled_validation_rules?.includes('B_WORK_TIME')" class="bs-missing">B_WORK_TIME: OFF</span><span class="bs-updated" :title="stamp(view.lifecycle.updated_at)">Cập nhật {{stamp(view.lifecycle.updated_at)}}</span></footer>
  <p class="bs-hint">{{view.calendar.validation_scope==='CURRENT_OPERATIONAL_POLICY'?'Kiểm tra quyền hỗ trợ và biên vận hành hiện tại.':'Kiểm tra theo cấu hình của phiên bản đã lưu.'}}</p>
  <div class="bs-details-row">
   <details v-if="view.lifecycle.recovery_history?.length" class="bs-details"><summary>Lịch sử mở lại V1 ({{view.lifecycle.recovery_history.length}})</summary><div class="bs-history"><table class="data-table"><thead><tr><th>Thời gian mở lại</th><th>V1 chốt trước</th><th>Trạng thái</th><th>Bản lưu</th></tr></thead><tbody><tr v-for="r in view.lifecycle.recovery_history" :key="r.id"><td>{{stamp(r.created_at)}}</td><td>{{r.source_approved_by}} · {{stamp(r.source_approved_at)}}</td><td>{{r.finalized_at?'Đã chốt lại '+stamp(r.finalized_at):'Đang lập lại'}}</td><td><a class="bs-button" :href="`/api/versions/${r.source_version_id}/export`">V1 cũ</a> <a class="bs-button" :href="`/api/business/months/${monthId}/recovery/${r.id}`" target="_blank" rel="noopener">Dữ liệu V2 cũ</a></td></tr></tbody></table></div></details>
   <details v-if="kind==='V1'&&view.lifecycle.publication_history?.length" class="bs-details"><summary>Lịch sử công bố dự kiến ({{view.lifecycle.publication_history.length}})</summary><div class="bs-history"><table class="data-table"><thead><tr><th>Thời gian công bố</th><th>Trạng thái</th><th></th></tr></thead><tbody><tr v-for="p in view.lifecycle.publication_history" :key="p.id"><td>{{stamp(p.published_at)}}</td><td>{{view.lifecycle.approved_at&&p.version_id===view.lifecycle.v1_id?'Bản đã chốt':'Bản tham khảo'}}</td><td><a class="bs-button" :href="`/api/versions/${p.version_id}/export`">Tải bản đã công bố</a></td></tr></tbody></table></div></details>
   <details class="bs-details"><summary>Chi tiết kiểm tra <span>({{view.findings?.length??0}})</span></summary><div class="bs-findings"><button class="bs-finding" v-for="(f,i) in view.findings" :key="i" @click="focusFinding(f)">{{f.rule_id}} · {{f.day}} · ID {{f.employee_id}} · {{f.message}}</button><p v-if="!view.findings?.length">Không có lỗi cứng từ Validator.</p></div></details>
   <details v-if="kind==='V2'" class="bs-details" @toggle="historyOpen=($event.target as HTMLDetailsElement).open"><summary>Lịch sử đổi ca <span>({{history.length}})</span></summary><div class="bs-history"><table class="data-table"><thead><tr><th>Thời gian</th><th>Người thực hiện</th><th>Nội dung</th><th></th></tr></thead><tbody><tr v-for="log in history" :key="log.id"><td>{{stamp(log.created_at)}}</td><td>{{log.actor}}</td><td>{{log.reason}}<span v-if="log.archived"> (V2 cũ đã lưu)</span><div v-for="c in log.changes" :key="`${c.employee_id}|${c.day}`">#{{c.employee_id}} · {{c.day}} · {{c.before}} → {{c.after}}</div></td><td><button class="bs-button" @click="undo(log)" :disabled="busy||changes.length>0||log.archived">Hoàn tác có kiểm tra</button></td></tr></tbody></table><p v-if="!history.length" class="bs-hint">Chưa có giao dịch đổi ca.</p></div></details>
   <details class="bs-details bs-info"><summary>Thông tin lịch</summary><div><p v-if="view.lifecycle">V1: {{view.lifecycle.v1_status}} · V2 revision {{view.lifecycle.revision}}<span v-if="view.lifecycle.approved_at"> · Duyệt bởi {{view.lifecycle.approved_by}} lúc {{stamp(view.lifecycle.approved_at)}}</span></p><p v-if="view.lifecycle.approved_history_gaps?.length">Thiếu V1 đã phê duyệt ở các tháng {{view.lifecycle.approved_history_gaps.join(', ')}}. Chưa tính các tháng này là lịch sử công bằng chính thức.</p><p>Chế độ nội bộ localhost; chưa có đăng nhập, phân quyền nhiều người dùng. Tên người thực hiện và đồng thuận được khai báo.</p><button v-if="draftAvailable&&!view.lifecycle.approved_at" class="bs-button" @click="adopt">Chọn bản nháp đang xem làm V1</button></div></details>
  </div>
 </template>
 <div v-else class="bs-empty"><strong>Chưa có lịch {{kind}}</strong><p>V0 từ kế hoạch năm; V1 từ REPAIR; V2 được tạo khi phê duyệt V1.</p><p>Không suy đoán phê duyệt từ dữ liệu cũ. Chế độ nội bộ chưa có đăng nhập, phân quyền nhiều người dùng.</p><small v-if="view?.lifecycle">V2 revision {{view.lifecycle.revision}}</small></div>
 <div v-if="reopenPreview" class="bs-modal-backdrop" @click.self="!busy&&(reopenPreview=undefined)"><section class="bs-year-dialog" style="max-width:540px" role="dialog" aria-modal="true" aria-label="Mở lại V1 đã chốt" @keydown.esc="!busy&&(reopenPreview=undefined)"><header class="bs-dialog-heading"><h3>Mở lại V1 đã chốt</h3></header><div class="bs-year-content"><p>V1 đã chốt bởi {{reopenPreview.approved_by}} lúc {{stamp(reopenPreview.approved_at)}}.</p><p>Tạo bản nháp từ V1 chốt gần nhất để REPAIR. V2 hiện có {{reopenPreview.changed_cells}} ô khác V1.</p><p><strong>Khi chốt lại, toàn bộ V2 sẽ được thay bằng V1 mới; các đổi ca cũ không được giữ trong lịch mới.</strong></p><p>V2 tạm ngưng đổi ca trong khi lập lại. V0, các bản lịch cũ và nhật ký vẫn được giữ.</p><p v-if="error" role="alert">{{error}}</p><div class="bs-actions"><button class="bs-button" :disabled="busy" @click="reopenPreview=undefined">Hủy</button><button class="bs-button bs-primary" :disabled="busy" @click="confirmReopen">Mở V1 và REPAIR</button></div></div></section></div>
 <div v-if="showYear&&year" class="bs-modal-backdrop" @click.self="showYear=false"><section class="bs-year-dialog" role="dialog" aria-modal="true" aria-label="Thống kê công bằng năm" @keydown.esc="showYear=false"><header class="bs-dialog-heading"><div><h3>Thống kê công bằng · {{year.year}}</h3><p>V1 đã duyệt + V0 chưa duyệt. Không sử dụng V2.</p></div><button class="bs-button bs-quiet" @click="showYear=false" aria-label="Đóng thống kê">Đóng ×</button></header><div class="bs-year-content"><WorkCreditTable v-if="year.work_credit" :report="year.work_credit"/><select v-model="metric" aria-label="Chỉ tiêu thống kê"><option v-for="(label,key) in names" :value="key" :key="key">{{label}}</option></select><p class="bs-hint">Tháng chưa duyệt: {{year.unapproved_months.join(', ')||'Không có'}} <span v-if="year.missing_calendar_months.length">· Chưa có lịch: {{year.missing_calendar_months.join(', ')}}</span></p><div class="bs-history"><table class="data-table"><thead><tr><th>Nhân sự</th><th>V0 cả năm</th><th>V1 đã duyệt</th><th>V0 chưa duyệt</th><th>Dự báo năm</th><th>Lệch TB nhóm</th></tr></thead><tbody><tr v-for="e in year.employees" :key="e.employee_id"><td>{{e.name}} <small>{{e.group}}</small></td><td>{{e.plan[metric]??0}}</td><td>{{e.approved[metric]??0}}</td><td>{{e.future[metric]??0}}</td><td><strong>{{e.forecast[metric]??0}}</strong></td><td>{{e.deviation[metric]?.toFixed(2)}}</td></tr></tbody></table></div><details class="bs-details"><summary>So sánh các nhóm tương đương</summary><p v-for="(g,key) in year.groups" :key="key">Nhóm {{key}} · Min {{g[metric]?.min}} · Max {{g[metric]?.max}} · TB {{g[metric]?.mean.toFixed(2)}} · Chênh {{g[metric]?.gap}}</p></details></div></section></div>
</section>
</template>
<style scoped>
.business-panel{margin:14px 20px 10px;background:#fff;border:1px solid #d3dde7;border-radius:5px;min-width:0;color:#29465b;font-size:13px;overflow:hidden}
.bs-toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;border-bottom:1px solid #e1e7ed;flex-wrap:wrap}.bs-heading,.bs-actions{display:flex;align-items:center;gap:7px;flex-wrap:wrap}.bs-heading>strong{font-size:12px;letter-spacing:.25px;white-space:nowrap}.bs-heading>strong span{font-weight:500;color:#697d90}.bs-status{font-size:10px;line-height:20px;padding:0 6px;color:#64778a;background:#edf2f6;border-radius:3px;white-space:nowrap}.bs-status.is-approved{background:#e8f3ec;color:#367453}
select,input:not([type=checkbox]){font:inherit;font-size:12px;height:28px;min-width:0;border:1px solid #cdd9e3;border-radius:4px;color:#405970;background:#fff;padding:0 8px;outline:none}select:focus,input:focus-visible,.bs-button:focus-visible{outline:2px solid #78a8b9;outline-offset:1px}select{max-width:100%}.bs-version{width:190px}
.bs-button{display:inline-flex;align-items:center;justify-content:center;gap:5px;min-height:28px;padding:4px 9px;border:1px solid #cbd7e2;border-radius:4px;background:#fff;color:#3b5c72;font:500 12px/18px "Segoe UI",Arial,sans-serif;cursor:pointer;white-space:nowrap;text-decoration:none}.bs-button:hover{background:#edf5f8;border-color:#87acba;color:#27677a}.bs-button:disabled{opacity:.45;cursor:default}.bs-primary{background:#27677a;border-color:#27677a;color:#fff}.bs-primary:hover{background:#347f91;color:#fff}.bs-quiet{background:transparent;border-color:transparent;color:#738497}
.bs-filters{display:flex;align-items:center;gap:12px;padding:8px 12px;background:#fafcfd;border-bottom:1px solid #e2e8ee;flex-wrap:wrap}.bs-filters>select{width:130px}.bs-search{width:175px}.bs-check{display:inline-flex!important;align-items:center;gap:5px!important;font-size:12px;color:#62788d;cursor:pointer;white-space:nowrap}.bs-check input{margin:0;accent-color:#27677a;width:13px;height:13px}.bs-legend{margin-left:auto;display:flex;align-items:center;gap:6px;font-size:11px;color:#8b97a3;white-space:nowrap}.bs-legend>span{padding:3px 5px;border-radius:3px}
.bs-inline-form{display:flex;align-items:center;gap:10px;padding:10px 12px;background:#f5f9fb;border-bottom:1px solid #dce7ed;flex-wrap:wrap}.bs-inline-form>label:not(.bs-check){display:flex;align-items:center;gap:7px;font-size:12px;color:#5f7589}.bs-inline-form input:not([type=checkbox]){width:155px}.bs-inline-form>span{font-size:12px;color:#75899a}.bs-swap-form{background:#f5f9fb}.bs-swap-form .bs-inline-form{border-bottom:0;padding-bottom:6px}.bs-swap-form>.bs-hint{padding:0 12px 9px;margin:0}.bs-hint{font-size:12px;line-height:1.5;color:#77899a;margin:8px 0}
.bs-alert{margin:0;display:flex;align-items:center;gap:8px;padding:7px 12px;font-size:12px;line-height:1.5;background:#fff8ea;color:#8a6429;border-bottom:1px solid #efdfbf}.is-error{background:#fff0ee;color:#a34235}.is-success{background:#edf7f0;color:#387150}.bs-dismiss{margin-left:auto;background:none;border:0;color:inherit;font:18px/18px Arial;cursor:pointer;padding:0 3px}
.bs-footer{display:flex;align-items:center;gap:12px;flex-wrap:wrap;padding:8px 12px;border-top:1px solid #dce4eb;font-size:11px;color:#7b8b9a;background:#fafcfd}.bs-missing{color:#9a7a3e}.bs-updated{margin-left:auto}.bs-details-row{padding:0 12px;display:flex;align-items:flex-start;gap:20px;flex-wrap:wrap}.bs-details{margin:9px 0;font-size:12px;min-width:0}.bs-details summary{font-size:12px;color:#607c91;line-height:20px;cursor:pointer}.bs-details summary span{color:#8d9aaa}.bs-details[open]{flex:1 0 100%;width:100%}.bs-details>div{padding:8px 0}.bs-details p{font-size:12px;color:#75879a;line-height:1.6;margin:5px 0}.bs-info{margin-left:auto}.bs-info[open]{margin-left:0}.bs-findings{font-size:12px;color:#a34c42}.bs-findings p{margin:5px 0}.bs-finding{display:block;text-align:left;background:none;border:0;color:#a34c42;font:inherit;padding:4px 0;cursor:pointer}.bs-history{overflow:auto}.bs-history .data-table{font-size:12px;margin:6px 0}.bs-history .data-table th,.bs-history .data-table td{padding:8px 10px}
.bs-preview{padding:10px 12px;background:#f2f8fa;border-top:1px solid #d7e7ed}.bs-preview-heading{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12px;flex-wrap:wrap}.bs-change-list{display:flex;gap:6px 20px;flex-wrap:wrap;margin-top:8px;font-size:12px;color:#678091}.bs-change-list>span{display:flex;gap:6px;align-items:center}.bs-change-list strong{font-weight:500;color:#35586e}.bs-code-before,.bs-code-after{padding:2px 5px;border-radius:3px;font-size:11px}.bs-code-before{background:#e8edf1;color:#728497;text-decoration:line-through}.bs-invalid{color:#a34c42}.bs-edit-hint{margin:0;padding:7px 12px;font-size:12px;color:#658091;background:#f3f8fa;border-bottom:1px solid #dfe9ef}.bs-change-list{max-height:150px;overflow:auto}
.bs-empty{padding:42px 20px;text-align:center;color:#8293a1;font-size:12px}.bs-empty strong{display:block;color:#537086;font-size:15px;margin-bottom:12px}.bs-empty p{line-height:1.6;margin:5px 0}
.business-panel :deep(.schedule-scroll){max-height:calc(100dvh - 255px);min-height:220px}.business-panel :deep(.schedule-table th),.business-panel :deep(.schedule-table td){width:30px;min-width:30px;height:29px;font-size:12px;padding:2px 3px}.business-panel :deep(.schedule-table thead th){height:25px;font-size:12px}.business-panel :deep(.schedule-table thead tr:nth-child(2) th){height:21px;font-size:10px}.business-panel :deep(.schedule-table .id-col){width:36px;min-width:36px;left:0;font-size:11px}.business-panel :deep(.schedule-table .name-col){width:180px;min-width:180px;max-width:180px;left:36px;font-size:12px;padding-left:9px;overflow:hidden;text-overflow:ellipsis}.business-panel :deep(.schedule-table .group-row td){height:24px;font-size:10px}.business-panel :deep(.schedule-table tfoot td),.business-panel :deep(.schedule-table tfoot th){height:23px;font-size:10px}.business-panel :deep(.schedule-table tfoot .check-PASS){background:#edf5ef;color:#547c60}.business-panel :deep(.schedule-table tfoot .check-FAIL){background:#ffebe6;color:#b24e3e}.business-panel :deep(.schedule-table tfoot .check-NA){background:#f0f2f4;color:#91a0ad}
.bs-modal-backdrop{position:fixed;inset:0;z-index:100;background:#152c4266;display:flex;align-items:center;justify-content:center;padding:24px}.bs-year-dialog{width:min(1060px,96vw);max-height:85dvh;display:flex;flex-direction:column;background:#fff;border-radius:6px;box-shadow:0 16px 64px #122e4930;overflow:hidden}.bs-dialog-heading{display:flex;align-items:center;justify-content:space-between;padding:15px 20px;border-bottom:1px solid #e2e9ef}.bs-dialog-heading h3{margin:0 0 4px;font-size:16px;color:#2c4b62}.bs-dialog-heading p{margin:0;color:#81909e;font-size:12px}.bs-year-content{padding:16px 20px;overflow:auto}
@media(max-width:1450px){.business-panel{margin:12px 16px 10px}.bs-toolbar{padding:8px 10px;gap:7px}.bs-heading>strong{display:none}.bs-version{width:185px}.bs-filters{padding:7px 10px;gap:9px}.bs-search{width:150px}.bs-legend{gap:3px}.bs-legend>span{padding:3px}.business-panel :deep(.schedule-table th),.business-panel :deep(.schedule-table td){width:26px;min-width:26px;font-size:11px}.business-panel :deep(.schedule-table .id-col){width:34px;min-width:34px}.business-panel :deep(.schedule-table .name-col){width:148px;min-width:148px;max-width:148px;left:34px}.business-panel :deep(.schedule-table tfoot td){font-size:9px}}
@media(max-width:1050px){.bs-legend{display:none}.bs-toolbar{align-items:flex-start}.bs-status{display:none}.bs-actions{gap:5px}.bs-button{font-size:11px;padding:4px 7px}.business-panel :deep(.schedule-scroll){max-height:calc(100dvh - 280px)}}
@media(max-width:700px){.business-panel{margin:10px}.bs-version{width:175px}.bs-heading{flex:1}.bs-filters{gap:8px}.bs-filters .bs-search{flex:1}.bs-updated{display:none}.bs-info{margin-left:0}.bs-modal-backdrop{padding:10px}.bs-inline-form>label:not(.bs-check){flex-wrap:wrap}.bs-inline-form input:not([type=checkbox]){width:130px}}
</style>
