<script setup lang="ts">
import {ref,watch} from 'vue'
import {ElMessage} from 'element-plus'
import {usePlanning,api,post} from '../store'
import type {Job} from '../types'
import {jobStatusLabel} from '../jobPresentation'
defineProps<{versionId?:string}>()
const store=usePlanning(),emit=defineEmits<{view:[id:string];refresh:[id:string];job:[job:Job];validate:[]}>()
const audit=ref<{id:number;created_at:string;action:string;entity_id:string}[]>([])
async function load(){try{audit.value=await api('/audit')}catch(e){store.error=String(e)}}
async function restore(id:string){
 try{const r=await post<{version_id:string}>(`/versions/${id}/restore`,{revision:store.revision});ElMessage.success('Đã tạo phiên bản con');emit('refresh',r.version_id)}
 catch(e){store.error=String(e);ElMessage.error(String(e))}
}
watch(()=>store.revision,load,{immediate:true})
</script>
<template>
 <section class="page-content"><div class="section-heading"><h2>Phiên bản và lần chạy Solver</h2><el-button @click="emit('validate')" :disabled="!versionId">Kiểm tra lịch đang xem</el-button></div><table class="data-table"><thead><tr><th>Phiên bản</th><th>Trạng thái</th><th>Nguồn</th><th>Validator</th><th>Chứng minh</th><th></th></tr></thead><tbody><tr v-for="v in store.calendar?.versions" :key="v.id"><td>{{v.id.slice(0,8)}}<small>{{v.created_at}}</small></td><td>{{v.status}}</td><td>{{v.source}}</td><td>{{v.validation_status}}</td><td>{{v.proof.status}}</td><td><el-button size="small" @click="emit('view',v.id)">Xem lịch</el-button><el-button size="small" @click="restore(v.id)">Khôi phục thành nháp</el-button></td></tr></tbody></table><h3>Lần chạy</h3><table class="data-table"><thead><tr><th>Job</th><th>Chế độ</th><th>Trạng thái</th><th>Thời gian</th><th></th></tr></thead><tbody><tr v-for="j in store.jobs" :key="j.id"><td>{{j.id.slice(0,8)}}</td><td>{{j.mode}}</td><td>{{jobStatusLabel(j.status)}}</td><td>{{j.created_at}}</td><td><el-button size="small" @click="emit('job',j)">Chi tiết</el-button></td></tr></tbody></table><details><summary>Nhật ký thay đổi</summary><table class="data-table"><tbody><tr v-for="a in audit" :key="a.id"><td>{{a.created_at}}</td><td>{{a.action}}</td><td>{{a.entity_id}}</td></tr></tbody></table></details></section>
</template>
