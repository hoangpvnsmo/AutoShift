/* Only an isolated test server. No production URL is accepted. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs');
const {base,verifyFixture}=require('./e2e_environment.cjs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
 const page=await browser.newPage({viewport:{width:1680,height:1050}}),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 try{
 await verifyFixture(page);
 await page.goto(base+'/annual');
 const panel=page.locator('.replan-panel');
 await panel.getByRole('button',{name:'Khai báo REPLAN',exact:true}).click();
 await panel.locator('input[type=date]').fill('2028-12-01');
 await panel.locator('input[placeholder="Biến động dài hạn cần điều chỉnh"]').fill('Browser: withdrawal of employee 7');
 await panel.locator('input[type=number]').first().fill('12');
 await panel.getByRole('button',{name:'Thêm biến động nhân sự',exact:true}).click();
 await panel.getByLabel('ID nhân sự REPLAN').fill('7');
 await panel.getByLabel('ID nhân sự REPLAN').press('Tab');
 const old=await(await page.request.get(base+'/api/annual-plans/1/revisions/0')).json();
 await panel.getByRole('button',{name:'Xem phạm vi',exact:true}).click();
 await panel.getByText(/nguồn V0-R0/).waitFor();
 const same=await(await page.request.get(base+'/api/annual-plans/1/revisions')).json();
 if(same.length!==1)throw Error('Preview created an official revision');
 await panel.getByRole('button',{name:'Chạy REPLAN',exact:true}).click();
 await panel.getByRole('button',{name:'Xác nhận áp dụng REPLAN',exact:true}).waitFor({timeout:90000});
 await panel.getByText('Cân bằng từng tháng · nhóm SHIFT',{exact:true}).waitFor();
 if(!await panel.getByRole('columnheader',{name:'Tăng/giảm so với nền',exact:true}).count())throw Error('Ambiguous REPLAN change column');
 if(await panel.locator('tfoot tr').count()!==9)throw Error('Missing nine business checks');
 if(!await panel.locator('.code-cell.changed').count())throw Error('Changed cells not highlighted');
 await page.screenshot({path:'artifacts/replan-review.png',fullPage:true});
 const running=await(await page.request.get(base+'/api/annual-plans/1/revisions')).json();
 if(running.length!==1)throw Error('Trial changed the official revision');
 await Promise.all([page.waitForResponse(r=>r.url().includes('/replan/')&&r.url().endsWith('/confirm')&&r.ok()),panel.getByRole('button',{name:'Xác nhận áp dụng REPLAN',exact:true}).click()]);
 await panel.getByText('Đã áp dụng vào V0.',{exact:false}).waitFor();
 const history=await(await page.request.get(base+'/api/annual-plans/1/revisions')).json();
 if(history.length!==2||history[0].number!==1)throw Error('Expected R0 and R1');
 const unchanged=await(await page.request.get(base+'/api/annual-plans/1/revisions/0')).json();
 if(JSON.stringify(old)!==JSON.stringify(unchanged))throw Error('Old V0 changed');
 await panel.locator('.replan-history summary').click();
 const selectors=panel.locator('.replan-history select');await selectors.nth(0).selectOption('1');await selectors.nth(1).selectOption('0');
 await panel.getByRole('button',{name:'Xem / so sánh',exact:true}).click();
 if(!(await page.request.get(base+'/api/annual-plans/1/revisions/1/export')).ok())throw Error('Excel export failed');
 await page.screenshot({path:'artifacts/replan-browser.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync('artifacts/replan-browser.json',JSON.stringify({passed:true,errors,preview_readonly:true,trial_no_revision:true,changes_highlighted:true,nine_checks:true,confirm_atomic_revision:true,old_v0_immutable:true,history_compare:true,excel_export:true},null,2));
 console.log('PASS REPLAN browser: preview, solve, checks, compare, confirm, R0 history and export');
 }catch(e){await page.screenshot({path:'artifacts/replan-browser-failure.png',fullPage:true});throw e}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
