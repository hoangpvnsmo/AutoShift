/* Isolated fixture server only. Never set this to the production URL. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs');const {base,verifyFixture}=require('./e2e_environment.cjs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
 const page=await browser.newPage({viewport:{width:1680,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 const get=async path=>{const r=await page.request.get(base+'/api'+path);if(!r.ok())throw Error(await r.text());return r.json()};
 try{
 await verifyFixture(page);
 const health=await get('/health');if(!health.database.includes('admin_support_e2e_'))throw Error('Requires the isolated ADMIN fixture database');
 const original=await get('/business/months/1?kind=V2');
 await page.goto(base+'/employees');const panel=page.locator('.admin-support-settings');await panel.getByText('Quyền hỗ trợ trực của ADMIN',{exact:true}).waitFor();
 async function setDefault(id,value){
  await panel.getByLabel('Hỗ trợ mặc định Admin '+id,{exact:true}).setChecked(value);
  await Promise.all([page.waitForResponse(r=>r.url().endsWith(`/employees/${id}/admin-support`)&&r.request().method()==='PUT'&&r.ok()),panel.getByLabel('Lưu mặc định Admin '+id,{exact:true}).click()]);
 }
 await setDefault(19,false);await panel.locator('.support-warning').waitFor();
 let current=await get('/business/months/1?kind=V2');
 if(JSON.stringify(original.calendar.assignments)!==JSON.stringify(current.calendar.assignments))throw Error('Changing permission mutated official V2');
 if(!current.findings.some(f=>f.rule_id==='D_ALLOWED'))throw Error('Current Validator did not enforce the revoked right');
 await setDefault(19,true);
 for(const id of [22,23]){
  await setDefault(id,false);await panel.getByRole('button',{name:'Thêm ngoại lệ',exact:true}).click();
  await panel.getByLabel('ADMIN ngoại lệ',{exact:true}).selectOption(String(id));
  await panel.getByLabel('Bắt đầu ngoại lệ',{exact:true}).fill('2028-04-01');await panel.getByLabel('Kết thúc ngoại lệ',{exact:true}).fill('2028-05-31');
  await Promise.all([page.waitForResponse(r=>r.url().endsWith('/admin-support/exceptions')&&r.request().method()==='POST'&&r.ok()),panel.getByRole('button',{name:'Lưu ngoại lệ',exact:true}).click()]);
 }
 for(const [day,count] of [['2028-03-31',3],['2028-04-01',5],['2028-05-31',5],['2028-06-01',3]]){
  const policy=await get('/admin-support?day='+day);if(policy.employees.filter(e=>e.is_admin&&e.effective_allowed).length!==count)throw Error('Wrong permission count on '+day);
 }
 await panel.getByRole('button',{name:'Thêm ngoại lệ',exact:true}).click();await panel.getByLabel('ADMIN ngoại lệ',{exact:true}).selectOption('22');
 await panel.getByLabel('Bắt đầu ngoại lệ',{exact:true}).fill('2028-05-31');await panel.getByLabel('Kết thúc ngoại lệ',{exact:true}).fill('2028-06-02');await panel.getByLabel('Quyền ngoại lệ',{exact:true}).selectOption({label:'Không cho phép hỗ trợ'});
 await panel.getByRole('button',{name:'Lưu ngoại lệ',exact:true}).click();await panel.getByRole('alert').filter({hasText:'chồng lấn'}).waitFor();
 await panel.getByRole('button',{name:'Đóng',exact:true}).click();await setDefault(19,false);
 const state=await get('/health');const queued=await page.request.post(base+'/api/jobs',{data:{revision:state.revision,mode:'REPAIR',month_id:2,as_of:'2027-12-01T00:00:00+07:00',budget:12,repair_balance:false}});
 if(!queued.ok())throw Error(await queued.text());const job=await queued.json();let result;
 for(let i=0;i<200;i++){result=await get('/jobs/'+job.id);if(!['QUEUED','RUNNING','CANCELLING'].includes(result.status))break;await new Promise(r=>setTimeout(r,200))}
 if(result.status!=='SUCCEEDED')throw Error(JSON.stringify(result));
 const snap=await get('/versions/'+result.result.version_ids[0]+'/snapshot');if(snap.payload.rules.admin_support_permissions.defaults['19']!==false)throw Error('Missing captured personal right');
 const candidate=await get('/months/2/calendar?version_id='+result.result.version_ids[0]);
 if(candidate.assignments.some(c=>c.employee_id===19&&['1','2','3'].includes(c.code)))throw Error('REPAIR assigned forbidden ADMIN');
 current=await get('/business/months/1?kind=V2');if(JSON.stringify(original.calendar.assignments)!==JSON.stringify(current.calendar.assignments))throw Error('REPAIR changed approved April');
 await panel.getByLabel('Ngày xem quyền hỗ trợ',{exact:true}).fill('2028-05-31');await panel.getByRole('button',{name:'Tải lại quyền',exact:true}).click();
 await page.screenshot({path:'artifacts/admin-support-browser.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync('artifacts/admin-support-browser.json',JSON.stringify({passed:true,errors,default_right:true,inclusive_endpoints:true,three_to_five_to_three:true,contradictory_overlap_rejected:true,official_schedule_preserved:true,repair_enforced:true,snapshot_captured:true},null,2));
 console.log('PASS dated ADMIN rights, protected schedule warnings, overlap rejection, snapshots and real REPAIR');
 }catch(e){await page.screenshot({path:'artifacts/admin-support-browser-failure.png',fullPage:true});throw e}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
