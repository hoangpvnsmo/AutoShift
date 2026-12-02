import {createApp,h} from 'vue'
import {createPinia} from 'pinia'
import {createRouter,createWebHistory} from 'vue-router'
import {ElConfigProvider,ElAlert,ElButton,ElCheckbox,ElCheckboxGroup,ElDialog,ElForm,ElFormItem,ElInput,ElInputNumber,ElOption,ElRadioButton,ElRadioGroup,ElSelect,ElSwitch} from 'element-plus'
import vi from 'element-plus/es/locale/lang/vi'
import 'element-plus/dist/index.css'
import App from './App.vue'
import './style.css'
const router=createRouter({history:createWebHistory(),routes:['/','/requests','/employees','/rules','/annual','/history','/overtime'].map(path=>({path,component:{template:'<span />'}}))})
const app=createApp({render:()=>h(ElConfigProvider,{locale:vi},()=>h(App))}).use(createPinia()).use(router)
for(const component of [ElAlert,ElButton,ElCheckbox,ElCheckboxGroup,ElDialog,ElForm,ElFormItem,ElInput,ElInputNumber,ElOption,ElRadioButton,ElRadioGroup,ElSelect,ElSwitch])app.use(component)
app.mount('#app')
