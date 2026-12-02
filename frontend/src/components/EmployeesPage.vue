<script setup lang="ts">
import {reactive,ref,watch} from 'vue'
import {ElMessage} from 'element-plus'
import {usePlanning,api,put} from '../store'
import type {Employee,CalendarData} from '../types'
import AdminSupportSettings from './AdminSupportSettings.vue'

const store=usePlanning()
const emit=defineEmits<{refresh:[]}>()
const inputs=ref<CalendarData>()
let generation=0
async function load(){if(!store.monthId)return;const current=++generation;try{const data=await api<CalendarData>(`/months/${store.monthId}/inputs`);if(current===generation)inputs.value=data}catch(e){store.error=String(e)}}
watch(()=>[store.monthId,store.revision],load,{immediate:true})
const employeesDialog=ref(false),saving=ref(false)
const employeeForm=reactive({id:1,name:'',group:'SHIFT',is_leader:false,allowed_shifts:[1,2,3],target_credit:null as number|null})
function editEmployee(e?:Employee){
 Object.assign(employeeForm,e?{...e,allowed_shifts:[...e.allowed_shifts]}:{id:Math.max(0,...(inputs.value?.employees.map(e=>e.id)??[]))+1,name:'',group:'SHIFT',is_leader:false,allowed_shifts:[1,2,3],target_credit:null})
 employeesDialog.value=true
}
async function saveEmployee(){
 if(saving.value)return
 saving.value=true
 try{await put('/employees',{...employeeForm,revision:store.revision,month_ids:[store.monthId]});employeesDialog.value=false;ElMessage.success('Đã cập nhật nhân sự cho tháng đang chọn');emit('refresh')}
 catch(e){store.error=String(e);ElMessage.error(String(e))}
 finally{saving.value=false}
}
</script>
<template>
 <section class="page-content"><div class="section-heading"><div><h2>Nhân sự tháng {{store.calendar?.month.month}}/{{store.calendar?.month.year}}</h2><p>Quyền và vai trò được lưu theo tháng; lịch sử phiên bản giữ nguyên snapshot.</p></div><el-button type="primary" @click="editEmployee()">Thêm nhân sự</el-button></div><AdminSupportSettings :year="store.calendar?.month.year" :month="store.calendar?.month.month" @refresh="emit('refresh')"/><table class="data-table"><thead><tr><th>ID</th><th>Họ tên</th><th>Nhóm</th><th>Phụ trách</th><th>Quyền ca</th><th>Công chuẩn</th><th></th></tr></thead><tbody><tr v-for="e in inputs?.employees" :key="e.id"><td>{{e.id}}</td><td>{{e.name}}</td><td>{{e.group}}</td><td>{{e.is_leader?'Có':'Không'}}</td><td>{{e.allowed_shifts.join(', ')}}</td><td>{{e.target_credit??'Theo ngày làm việc tháng'}}</td><td><el-button size="small" @click="editEmployee(e)">Chỉnh sửa</el-button></td></tr></tbody></table></section>
<el-dialog v-model="employeesDialog" title="Nhân sự và quyền ca trong tháng" width="550px"><el-form label-position="top"><div class="form-pair"><el-form-item label="ID"><el-input-number v-model="employeeForm.id" :min="1"/></el-form-item><el-form-item label="Nhóm"><el-select v-model="employeeForm.group"><el-option value="SHIFT" label="SHIFT"/><el-option value="ADMIN" label="ADMIN"/></el-select></el-form-item></div><el-form-item label="Họ tên"><el-input v-model="employeeForm.name"/></el-form-item><el-checkbox v-model="employeeForm.is_leader">Phụ trách ca</el-checkbox><el-form-item label="Quyền đi ca"><el-checkbox-group v-model="employeeForm.allowed_shifts"><el-checkbox :value="1">Ca 1</el-checkbox><el-checkbox :value="2">Ca 2</el-checkbox><el-checkbox :value="3">Ca 3</el-checkbox></el-checkbox-group></el-form-item><el-form-item label="Công chuẩn riêng (trống = theo lịch tháng)"><el-input-number v-model="employeeForm.target_credit" :min="0"/></el-form-item></el-form><template #footer><el-button type="primary" @click="saveEmployee" :loading="saving">Lưu cho tháng đang chọn</el-button></template></el-dialog>
</template>
