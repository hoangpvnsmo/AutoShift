<script setup lang="ts">
import {ref,watch} from 'vue'
import {ElMessage} from 'element-plus'
import {usePlanning,api,put} from '../store'
import type {CalendarData,DemandRow,RuleResponse} from '../types'
import OvertimeSettings from './OvertimeSettings.vue'

const store=usePlanning(),emit=defineEmits<{refresh:[]}>()
const rules=ref<RuleResponse>(),rulesForm=ref<Record<string,number|boolean>>({})
const holidayText=ref(''),demandRows=ref<DemandRow[]>([]),assumptions=ref(''),inputConfirmed=ref(false),saving=ref(false)
const hardRuleKeys=['max_consecutive_night_shifts','max_consecutive_shift_days','min_rest_hours','min_leaders_per_shift','min_previous_day_staff']
const softRuleKeys=['balance_shift_types','balance_night_shifts','balance_holiday_shifts','balance_weekend_shifts','balance_rest_days','minimize_shift_changes','honor_preferences']
const ruleNames:Record<string,string>={max_consecutive_night_shifts:'Số ca đêm liên tiếp tối đa',max_consecutive_shift_days:'Số ngày trực liên tiếp tối đa',min_rest_hours:'Giờ nghỉ tối thiểu giữa các ca trực',min_leaders_per_shift:'Số phụ trách tối thiểu mỗi ca',min_previous_day_staff:'Số người nối tiếp ngày trước',balance_shift_types:'E01 · Cân bằng loại ca',balance_night_shifts:'E02 · Cân bằng ca đêm',balance_holiday_shifts:'E03a · Cân bằng trực lễ',balance_weekend_shifts:'E03b · Cân bằng trực cuối tuần',balance_rest_days:'E04 · Phân bố ngày nghỉ',minimize_shift_changes:'E05 · Luân phiên linh hoạt',honor_preferences:'E06 · Nguyện vọng mềm'}
async function load(){
 if(!store.monthId)return
 const monthId=store.monthId
 try{
  const [result,inputs]=await Promise.all([api<RuleResponse>(`/months/${monthId}/rules`),api<CalendarData>(`/months/${monthId}/inputs`)])
  if(monthId!==store.monthId)return
  rules.value=result
  rulesForm.value=Object.fromEntries([...hardRuleKeys,...softRuleKeys].map(k=>[k,(result.profile.rules.optimization[k]??result.profile.rules[k]) as number|boolean]))
  holidayText.value=inputs.days.filter(d=>d.holiday).map(d=>d.date).join('\n')??''
  demandRows.value=inputs.demands.map(d=>({...d}))??[]
  assumptions.value=inputs.month.assumptions??'';inputConfirmed.value=inputs.month.input_confirmed??false
 }catch(e){store.error=String(e)}
}
async function save(path:string,body:object,message:string){
 if(saving.value)return
 saving.value=true
 try{await put(`/months/${store.monthId}/${path}`,{...body,revision:store.revision});ElMessage.success(message);emit('refresh')}
 catch(e){store.error=String(e);ElMessage.error(String(e))}finally{saving.value=false}
}
const saveRules=()=>save('rules',rulesForm.value,'Đã tạo revision cấu hình mới')
const saveCalendar=()=>save('configuration',{holidays:holidayText.value.split(/[\n,]+/).map(d=>d.trim()).filter(Boolean),demands:demandRows.value,input_confirmed:inputConfirmed.value,assumptions:assumptions.value},'Đã lưu cấu hình tháng')
watch(()=>[store.monthId,store.revision],load,{immediate:true})
</script>
<template>
 <section v-if="rules" class="page-content"><div class="section-heading"><div><h2>Rule profile #{{rules.profile.id}} · revision {{rules.profile.revision}}</h2><p>Chỉ hiển thị tùy chọn mà Solver hiện hỗ trợ. Thay đổi tạo revision mới.</p></div><el-button type="primary" @click="saveRules">Lưu revision quy tắc</el-button></div><OvertimeSettings @refresh="emit('refresh')"/><div class="rules-grid"><div><h3>Ràng buộc cứng</h3><label v-for="k in hardRuleKeys" :key="k" class="rule-field">{{ruleNames[k]}}<el-input-number v-model="rulesForm[k]" :min="k==='min_rest_hours'?0:1" :max="31"/></label></div><div><h3>Mục tiêu mềm theo thứ tự</h3><label v-for="k in softRuleKeys" :key="k" class="rule-field">{{ruleNames[k]}}<el-switch v-model="rulesForm[k]"/></label></div></div><details><summary>Giải thích nghiệp vụ A/B/C/D và E01–E06</summary><table class="data-table"><tbody><tr v-for="r in rules.catalog.filter((r)=>!r.id.startsWith('CFG_')&&r.id!=='REPAIR')" :key="r.id"><th>{{r.id}} · {{r.title}}</th><td>{{r.criterion}}</td></tr></tbody></table></details><h3>Ngày lễ và nhu cầu tháng</h3><div class="rules-grid"><label>Ngày lễ (YYYY-MM-DD, mỗi dòng một ngày)<el-input v-model="holidayText" type="textarea" :rows="5"/></label><label>Giả định dữ liệu<el-input v-model="assumptions" type="textarea" :rows="4"/><el-checkbox v-model="inputConfirmed">Dữ liệu tháng đã được xác nhận</el-checkbox></label></div><details><summary>Nhu cầu từng ngày / ca ({{demandRows.length}} dòng)</summary><table class="data-table"><thead><tr><th>Ngày</th><th>Ca</th><th>Số người</th></tr></thead><tbody><tr v-for="row in demandRows" :key="row.day+'-'+row.shift"><td>{{row.day}}</td><td>{{row.shift}}</td><td><el-input-number v-model="row.count" :min="0" :max="1000" size="small"/></td></tr></tbody></table></details><el-button type="primary" @click="saveCalendar">Lưu cấu hình tháng</el-button></section>
</template>
