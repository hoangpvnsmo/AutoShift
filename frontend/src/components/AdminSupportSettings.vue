<script setup lang="ts">
import {computed,ref,watch} from 'vue'
import {api,put,post} from '../store'
const props=defineProps<{year?:number;month?:number}>()
const emit=defineEmits<{refresh:[]}>()
const day=ref(props.year?`${props.year}-${String(props.month??1).padStart(2,'0')}-01`:new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Bangkok'}))
const data=ref<any>(),pending=ref(0),error=ref(''),message=ref(''),editor=ref<any>(),showAll=ref(false)
const busy=computed(()=>pending.value>0)
const people=computed(()=>data.value?.employees.filter((e:any)=>showAll.value||e.is_admin)??[])
const exceptions=computed(()=>data.value?.exceptions.filter((r:any)=>people.value.some((e:any)=>e.employee_id===r.employee_id))??[])
const name=(id:number)=>data.value?.employees.find((e:any)=>e.employee_id===id)?.name??String(id)
let loadNumber=0
async function load(){const number=++loadNumber,result=await api('/admin-support?day='+day.value);if(number===loadNumber)data.value=result}
async function act(fn:()=>Promise<void>){pending.value++;error.value='';try{await fn()}catch(e){error.value=String(e)}finally{pending.value--}}
watch(()=>[props.year,props.month],([year,month])=>{if(year)day.value=`${year}-${String(month??1).padStart(2,'0')}-01`})
watch(day,()=>act(load),{immediate:true})
function start(row?:any){editor.value=row?{...row}:{employee_id:people.value[0]?.employee_id,valid_from:day.value,valid_until:day.value,allowed:true}}
async function changed(result:any){
 message.value='Đã lưu quyền hỗ trợ. Lịch hiện có giữ nguyên.'
 if(result.affected_months?.length)message.value+=' Tháng cần xem xét: '+result.affected_months.map((m:any)=>`${m.month}/${m.year}`).join(', ')+'.'
 await load();emit('refresh')
}
async function saveDefault(e:any){await act(async()=>changed(await put(`/employees/${e.employee_id}/admin-support`,{revision:data.value.revision,allowed:e.default_allowed})))}
async function saveException(){await act(async()=>{
 const row=editor.value,body={revision:data.value.revision,employee_id:Number(row.employee_id),valid_from:row.valid_from,valid_until:row.valid_until,allowed:row.allowed}
 const result=row.id?await put('/admin-support/exceptions/'+row.id,body):await post('/admin-support/exceptions',body)
 editor.value=undefined;await changed(result)
})}
async function remove(row:any){await act(async()=>{
 await changed(await api('/admin-support/exceptions/'+row.id,{method:'DELETE',body:JSON.stringify({revision:data.value.revision})}))
})}
</script>

<template>
<section class="admin-support-settings">
 <header><div><h3>Quyền hỗ trợ trực của ADMIN</h3><p>Ngoại lệ có hiệu lực ưu tiên hơn mặc định; tính cả ngày bắt đầu và kết thúc. Hết ngoại lệ tự trở về mặc định.</p></div><button @click="start()" :disabled="busy||!people.length">Thêm ngoại lệ</button></header>
 <p>Được hỗ trợ là quyền cho phép, không bắt buộc đi ca. Vẫn phải đủ quyền ca, điều kiện ĐĐPT và các quy tắc hiện hành; không huy động thêm để cân số ca ADMIN.</p>
 <div class="support-row"><label>Xem quyền riêng tại ngày <input type="date" v-model="day" :disabled="busy" aria-label="Ngày xem quyền hỗ trợ"/></label><button @click="act(load)" :disabled="busy">Tải lại quyền</button><label><input type="checkbox" v-model="showAll" :disabled="busy"/>Hiện cả nhân sự SHIFT để chuẩn bị chuyển nhóm</label></div>
 <p v-if="error" role="alert" class="support-error">{{error}}</p><p v-if="message" role="status">{{message}}</p>
 <div class="support-scroll"><table class="data-table"><thead><tr><th>Nhân sự</th><th>Cho phép hỗ trợ mặc định</th><th>Quyền riêng tại {{day}}</th><th></th></tr></thead><tbody><tr v-for="e in people" :key="e.employee_id"><td>{{e.name}}</td><td><label><input type="checkbox" v-model="e.default_allowed" :disabled="busy" :aria-label="`Hỗ trợ mặc định ${e.name}`"/>Cho phép</label></td><td>{{e.effective_allowed?'Cho phép':'Không cho phép'}}</td><td><button @click="saveDefault(e)" :disabled="busy" :aria-label="`Lưu mặc định ${e.name}`">Lưu mặc định</button></td></tr><tr v-if="!people.length"><td colspan="4">Chưa có ADMIN. Thêm nhân sự hoặc chọn hiện cả SHIFT để chuẩn bị quyền khi chuyển nhóm.</td></tr></tbody></table></div>
 <div v-if="editor" class="support-editor"><h4>{{editor.id?'Sửa ngoại lệ':'Ngoại lệ theo khoảng ngày'}}</h4><div class="support-row"><label>Nhân sự <select v-model.number="editor.employee_id" :disabled="!!editor.id" aria-label="ADMIN ngoại lệ"><option v-for="e in people" :key="e.employee_id" :value="e.employee_id">{{e.name}}</option></select></label><label>Từ ngày <input type="date" v-model="editor.valid_from" aria-label="Bắt đầu ngoại lệ"/></label><label>Đến hết ngày <input type="date" v-model="editor.valid_until" aria-label="Kết thúc ngoại lệ"/></label><label>Quyền <select v-model="editor.allowed" aria-label="Quyền ngoại lệ"><option :value="true">Cho phép hỗ trợ</option><option :value="false">Không cho phép hỗ trợ</option></select></label><button :disabled="busy||!editor.employee_id||!editor.valid_from||!editor.valid_until||editor.valid_from>editor.valid_until" @click="saveException">Lưu ngoại lệ</button><button @click="editor=undefined">Đóng</button></div></div>
 <details open><summary>Ngoại lệ hỗ trợ · {{exceptions.length}} khoảng thời gian</summary><div class="support-scroll"><table class="data-table"><thead><tr><th>Nhân sự</th><th>Từ ngày</th><th>Đến hết ngày</th><th>Quyền</th><th></th></tr></thead><tbody><tr v-for="r in exceptions" :key="r.id"><td>{{name(r.employee_id)}}</td><td>{{r.valid_from}}</td><td>{{r.valid_until}}</td><td>{{r.allowed?'Cho phép':'Không cho phép'}}</td><td><button @click="start(r)" :disabled="busy">Sửa</button> <button @click="remove(r)" :disabled="busy">Xóa ngoại lệ</button></td></tr><tr v-if="!exceptions.length"><td colspan="5">Chưa có ngoại lệ; áp dụng quyền mặc định và các điều kiện đi ca hiện hành.</td></tr></tbody></table></div></details>
 <details v-if="data?.warnings?.length" open class="support-warning"><summary>{{data.warnings.length}} ô lịch cần xem xét · {{data.warnings.filter((w:any)=>w.approved).length}} ô thuộc lịch đã duyệt/hiện hành</summary><p>Thay đổi quyền không tự sửa V1 đã phê duyệt hoặc V2. Người quản lý cần xử lý xung đột theo quy trình điều chỉnh lịch.</p><div class="support-scroll"><table class="data-table"><thead><tr><th>Nhân sự</th><th>Ngày</th><th>Ca</th><th>Lịch</th><th>Trạng thái</th></tr></thead><tbody><tr v-for="w in data.warnings.slice(0,80)" :key="`${w.kind}|${w.month_id}|${w.employee_id}|${w.day}`"><td>{{w.name}}</td><td>{{w.day}}</td><td>{{w.code}}</td><td>{{w.kind}}</td><td>{{w.approved?'Đã duyệt / hiện hành':'Kế hoạch / bản nháp'}}</td></tr></tbody></table></div><p v-if="data.warnings.length>80">Hiển thị 80 ô đầu tiên.</p></details>
 <p class="support-help">Ngắn hạn: chạy REPAIR/CASCADE cho các tháng bị ảnh hưởng. Dài hạn: dùng REPLAN từ ngày hiệu lực. Không cần sao chép quyền cho từng tháng. Quyền mặc định chưa khai báo giữ cách cho phép cũ và vẫn chịu quyền ca hiện có.</p>
</section>
</template>

<style scoped>
.admin-support-settings{border:1px solid #d5dfe7;border-radius:5px;padding:14px;margin:14px 0;background:#f8fbfc;color:#36566b;font-size:13px}.admin-support-settings header{display:flex;justify-content:space-between;align-items:center;gap:12px}.admin-support-settings h3{margin:0;font-size:15px}.admin-support-settings p{font-size:12px;line-height:1.6;margin:8px 0}.support-row{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:12px 0}.support-row label{display:flex;align-items:center;gap:6px}button,input:not([type=checkbox]),select{font:inherit;font-size:12px;min-height:29px;border:1px solid #cbd8e2;border-radius:4px;padding:4px 8px;background:#fff;color:#36566b}button{cursor:pointer;white-space:nowrap}button:disabled{opacity:.5;cursor:default}.support-scroll{max-height:320px;overflow:auto}.data-table{font-size:12px}.data-table td,.data-table th{padding:8px}.support-editor{padding:12px;background:#eef5f7;border:1px solid #d5e3e9;border-radius:4px;margin:12px 0}.support-editor h4{margin:0}.support-warning{border-left:3px solid #c98b32;padding:8px 12px;margin-top:12px;background:#fff8ec}.support-error{padding:9px;background:#fff0ee;color:#a34235}details{margin-top:12px}.support-help{color:#607b8b}
</style>
