<script setup lang="ts">
import {reactive,ref} from 'vue'
import {ElMessage} from 'element-plus'
import {usePlanning,api,post} from '../store'
import type {Code,RequestRow,Employee,CalendarData} from '../types'
const store=usePlanning(),emit=defineEmits<{saved:[]}>()
const requestDialog=ref(false),saving=ref(false)
const employees=ref<Employee[]>([])
const requestForm=reactive({employee_ids:[] as number[],from_date:'',to_date:'',code:'DT' as Code,reason:'',status:'APPROVED',replace_ids:[] as string[]})
async function open(id?:number,day?:string,replace:RequestRow[]=[]){
 const first=day??store.calendar?.days[0]?.date??new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Bangkok'})
 Object.assign(requestForm,{employee_ids:id?[id]:[],from_date:first,to_date:first,code:replace[0]?.code??'DT',reason:replace[0]?.reason??'',status:'APPROVED',replace_ids:replace.map(r=>r.id)})
 requestDialog.value=true
 employees.value=store.calendar?.employees??[]
 const monthId=store.monthId
 try{if(monthId){const inputs=await api<CalendarData>(`/months/${monthId}/inputs`);if(monthId===store.monthId)employees.value=inputs.employees}}
 catch(e){store.error=String(e)}
}
async function saveRequest(){
 if(saving.value)return
 saving.value=true
 try{await post('/requests/batch',{...requestForm,revision:store.revision});requestDialog.value=false;ElMessage.success('Đã lưu yêu cầu. Overlay đã cập nhật; ca cũ vẫn giữ nguyên.');emit('saved')}
 catch(e){store.error=String(e);ElMessage.error(String(e))}finally{saving.value=false}
}
defineExpose({open})
</script>
<template>
<el-dialog v-model="requestDialog" title="Khai báo yêu cầu / nhập hàng loạt" width="650px"><el-form label-position="top"><el-form-item label="Nhân sự (chọn nhiều người)"><el-select v-model="requestForm.employee_ids" multiple filterable style="width:100%"><el-option v-for="e in employees" :key="e.id" :value="e.id" :label="`${e.id} · ${e.name}`"/></el-select><div class="selection-tools"><el-button size="small" @click="requestForm.employee_ids=employees.filter(e=>e.group==='SHIFT').map(e=>e.id)??[]">Chọn nhóm SHIFT</el-button><el-button size="small" @click="requestForm.employee_ids=employees.filter(e=>e.group==='ADMIN').map(e=>e.id)??[]">Chọn nhóm ADMIN</el-button></div></el-form-item><div class="form-pair"><el-form-item label="Từ ngày"><input type="date" v-model="requestForm.from_date"/></el-form-item><el-form-item label="Đến ngày"><input type="date" v-model="requestForm.to_date"/></el-form-item></div><div class="form-pair"><el-form-item label="Mã yêu cầu"><el-select v-model="requestForm.code"><el-option v-for="c in ['OFF','CT','DT','BKD','1','2','3']" :key="c" :value="c" :label="c"/></el-select></el-form-item><el-form-item label="Trạng thái"><el-select v-model="requestForm.status"><el-option value="APPROVED" label="Đã duyệt, chờ áp dụng"/><el-option value="SUBMITTED" label="Chờ duyệt"/><el-option value="DRAFT" label="Bản nháp"/></el-select></el-form-item></div><el-form-item label="Lý do"><el-input v-model="requestForm.reason" type="textarea" :rows="3"/></el-form-item><p v-if="requestForm.replace_ids.length" class="notice">Đang thay thế {{requestForm.replace_ids.length}} yêu cầu. Yêu cầu cũ sẽ được hủy có lưu lịch sử.</p><p>Yêu cầu mới hiển thị ngay dưới dạng overlay. Lịch áp dụng chỉ thay đổi sau REPAIR và bước duyệt.</p></el-form><template #footer><el-button @click="requestDialog=false">Đóng</el-button><el-button type="primary" @click="saveRequest">Lưu yêu cầu</el-button></template></el-dialog>
</template>
