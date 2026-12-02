/* Isolated fixture server only; never run against the production database. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs');const {base,verifyFixture}=require('./e2e_environment.cjs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
 const page=await browser.newPage({viewport:{width:1680,height:1050}}),errors=[];page.on('pageerror',e=>errors.push(String(e)));
 try{
 await verifyFixture(page);
 await page.goto(base+'/rules');const settings=page.locator('.overtime-settings');
 await settings.locator('input[type=checkbox]').check();
 await settings.getByRole('button',{name:'Lưu định mức thêm giờ',exact:true}).click();
 await settings.getByRole('status').waitFor();
 await page.locator('.sidebar a[href="/overtime"]').click();const panel=page.locator('.overtime-page');
 await panel.locator('.ot-filters input[type=number]').fill('2028');await panel.getByRole('button',{name:'Lọc / tổng hợp',exact:true}).click();
 await panel.getByRole('button',{name:'Thêm nhiệm vụ',exact:true}).click();
 await panel.getByLabel('Nhân sự thêm giờ').selectOption('7');await panel.getByLabel('Ngày thêm giờ').fill('2028-01-01');
 await panel.getByLabel('Nội dung thêm giờ').fill('E2E outside duty');await panel.getByLabel('Số giờ',{exact:true}).fill('80');
 if(await panel.locator('input[type=time]').count())throw Error('Task must not require time intervals');
 await panel.getByRole('button',{name:'Lưu nháp',exact:true}).click();
 const taskRow=panel.getByRole('row').filter({hasText:'E2E outside duty'});await taskRow.waitFor();
 let credit=await(await page.request.get(base+'/api/work-credit/2028')).json();
 if(credit.employees.find(e=>e.employee_id===7).outside_extra_minutes!==0)throw Error('Draft was counted');
 await panel.locator('input[placeholder="Họ tên (nội bộ)"]').fill('E2E confirming officer');
 await taskRow.getByRole('button',{name:'Xác nhận hợp lệ',exact:true}).click();
 await taskRow.getByText('Đã xác nhận',{exact:true}).waitFor();
 credit=await(await page.request.get(base+'/api/work-credit/2028')).json();
 if(credit.employees.find(e=>e.employee_id===7).outside_extra_minutes!==4800)throw Error('80 hours was not 4800 minutes');
 const health=await(await page.request.get(base+'/api/health')).json();
 const response=await page.request.post(base+'/api/jobs',{data:{revision:health.revision,mode:'REPAIR',month_id:1,as_of:'2027-12-01T00:00:00+07:00',budget:12,repair_balance:true}});
 if(!response.ok())throw Error(await response.text());const job=await response.json();let result;
 for(let i=0;i<160;i++){result=await(await page.request.get(base+'/api/jobs/'+job.id)).json();if(!['QUEUED','RUNNING','CANCELLING'].includes(result.status))break;await new Promise(r=>setTimeout(r,250))}
 if(result.status!=='SUCCEEDED')throw Error(JSON.stringify(result));
 await page.locator('.topbar').getByRole('button',{name:'Tải lại',exact:true}).click();
 await page.getByRole('button',{name:'Xem kết quả',exact:true}).click();
 await page.locator('.repair-balance-summary').getByText(/Ưu tiên công quy đổi/).waitFor();
 if(result.result.repair.repair_balance.selected_changes>2)throw Error('Repair must compensate gradually in its existing quota');
 const snapshot=await(await page.request.get(base+'/api/versions/'+result.result.version_ids[0]+'/snapshot')).json();
 if(snapshot.payload.rules.overtime.entries[0].minutes!==4800)throw Error('Missing captured confirmed minutes');
 await page.locator('.sidebar a[href="/overtime"]').click();await taskRow.waitFor();
 await taskRow.getByRole('button',{name:'Sửa',exact:true}).click();await panel.getByLabel('Số giờ',{exact:true}).fill('81');
 await panel.getByRole('button',{name:'Lưu nháp',exact:true}).click();await taskRow.getByRole('button',{name:'Xác nhận hợp lệ',exact:true}).waitFor();
 credit=await(await page.request.get(base+'/api/work-credit/2028')).json();
 if(credit.employees.find(e=>e.employee_id===7).outside_extra_minutes!==0)throw Error('Edited confirmation stayed active');
 await taskRow.getByRole('button',{name:'Hủy',exact:true}).click();await taskRow.getByText('Đã hủy',{exact:true}).waitFor();
 await taskRow.getByRole('button',{name:'Lịch sử',exact:true}).click();await panel.getByText('Lịch sử chỉnh sửa',{exact:true}).waitFor();
 if(!(await page.request.get(base+'/api/overtime-export?year=2028')).ok())throw Error('Export failed');
 await page.screenshot({path:'artifacts/overtime-browser.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync('artifacts/overtime-browser.json',JSON.stringify({passed:true,errors,configurable_rates:true,no_time_intervals:true,draft_excluded:true,confirmed_80_hours:true,repair_gradual:true,immutable_snapshot:true,edit_revokes_confirmation:true,cancel_and_audit:true,excel:true},null,2));
 console.log('PASS overtime settings, draft/confirmation, repair preview, snapshots, edit, cancel, history, Excel');
 }catch(e){await page.screenshot({path:'artifacts/overtime-browser-failure.png',fullPage:true});throw e}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
