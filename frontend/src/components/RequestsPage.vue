<script setup lang="ts">
import {ref,reactive,watch} from 'vue'
import {ElMessage,ElTable,ElTableColumn,ElTabs,ElTabPane} from 'element-plus'
import {usePlanning,api,post,put} from '../store'
import type {RequestRow,PreferenceRow,Employee,CalendarData} from '../types'
const store=usePlanning(),emit=defineEmits<{request:[id?:number,day?:string,replace?:RequestRow[]];refresh:[]}>()
const requestRows=ref<RequestRow[]>([]),prefs=ref<PreferenceRow[]>([]),requestTab=ref('hard'),requestFilter=ref('')
const employees=ref<Employee[]>([]),inputs=ref<CalendarData>()
const preferenceForm=reactive({employee_id:undefined as number|undefined,day:'',kind:'PREFER_OFF',shift:undefined as number|undefined,weight:1})
const employeeName=(id:number)=>employees.value.find(e=>e.id===id)?.name??String(id)
const newRequest=(id?:number,day?:string,replace?:RequestRow[])=>emit('request',id,day,replace)
let generation=0
async function load(){
 const current=++generation
 try{const [requests,preferences,people,month]=await Promise.all([api<RequestRow[]>('/requests'),api<PreferenceRow[]>('/preferences'),api<Employee[]>('/employees'),store.monthId?api<CalendarData>(`/months/${store.monthId}/inputs`):undefined]);if(current!==generation)return;requestRows.value=requests;prefs.value=preferences;employees.value=people;inputs.value=month}
 catch(e){store.error=String(e)}
}
async function transition(r:RequestRow,status:string){
 try{await post(`/requests/${r.id}/status`,{revision:store.revision,request_revision:r.revision,status});ElMessage.success('Đã cập nhật trạng thái yêu cầu');emit('refresh')}
 catch(e){store.error=String(e);ElMessage.error(String(e))}
}
async function savePreference(){
 try{await put('/preferences',{...preferenceForm,shift:['PREFER_SHIFT','AVOID_SHIFT'].includes(preferenceForm.kind)?preferenceForm.shift:null,revision:store.revision});ElMessage.success('Đã lưu nguyện vọng mềm');emit('refresh')}
 catch(e){store.error=String(e);ElMessage.error(String(e))}
}
watch(()=>[store.monthId,store.revision],load,{immediate:true})
</script>
<template>
 <section class="page-content"><div class="section-heading"><div><h2>Yêu cầu bắt buộc và nguyện vọng mềm</h2><p>APPROVED: đã duyệt. APPLIED: đã được áp dụng trong phiên bản được xác nhận.</p></div><el-button type="primary" @click="newRequest()">Thêm / nhập hàng loạt</el-button></div><el-tabs v-model="requestTab"><el-tab-pane label="Yêu cầu bắt buộc" name="hard"><el-input v-model="requestFilter" placeholder="Lọc tên, mã, lý do…" style="width:320px" clearable/><div class="table-scroll"><table class="data-table"><thead><tr><th>Nhân sự</th><th>Ngày</th><th>Mã</th><th>Trạng thái</th><th>Lý do</th><th>Thao tác</th></tr></thead><tbody><tr v-for="r in requestRows.filter(r=>`${employeeName(r.employee_id)} ${r.code} ${r.reason}`.toLowerCase().includes(requestFilter.toLowerCase()))" :key="r.id"><td>{{employeeName(r.employee_id)}} <small>#{{r.employee_id}}</small></td><td>{{r.day}}</td><td :class="'code-'+r.code">{{r.code}}</td><td><span class="status-tag">{{r.status}}</span></td><td>{{r.reason}}</td><td><el-button size="small" v-if="r.status==='DRAFT'" @click="transition(r,'SUBMITTED')">Gửi duyệt</el-button><el-button size="small" v-if="r.status==='SUBMITTED'" @click="transition(r,'APPROVED')">Duyệt</el-button><el-button size="small" v-if="!['CANCELLED','REJECTED'].includes(r.status)" @click="transition(r,'CANCELLED')">Hủy</el-button><el-button size="small" v-if="!['CANCELLED','REJECTED'].includes(r.status)" @click="newRequest(r.employee_id,r.day,[r])">Thay thế</el-button></td></tr></tbody></table></div></el-tab-pane><el-tab-pane label="Nguyện vọng mềm" name="soft"><div class="inline-form"><el-select v-model="preferenceForm.employee_id" filterable placeholder="Nhân sự"><el-option v-for="e in inputs?.employees" :key="e.id" :value="e.id" :label="e.name"/></el-select><input type="date" v-model="preferenceForm.day"/><el-select v-model="preferenceForm.kind"><el-option v-for="(label,key) in {PREFER_OFF:'Muốn nghỉ OFF',PREFER_WORK:'Muốn đi ca',PREFER_SHIFT:'Muốn ca cụ thể',AVOID_SHIFT:'Tránh ca cụ thể'}" :key="key" :value="key" :label="label"/></el-select><el-input-number v-if="['PREFER_SHIFT','AVOID_SHIFT'].includes(preferenceForm.kind)" v-model="preferenceForm.shift" :min="1" :max="3"/><label>Trọng số<el-input-number v-model="preferenceForm.weight" :min="1" :max="10"/></label><el-button type="primary" @click="savePreference">Lưu</el-button></div><el-table :data="prefs"><el-table-column prop="employee_id" label="ID"/><el-table-column prop="day" label="Ngày"/><el-table-column prop="kind" label="Nguyện vọng"/><el-table-column prop="shift" label="Ca"/><el-table-column prop="weight" label="Trọng số"/></el-table></el-tab-pane></el-tabs></section>
</template>
