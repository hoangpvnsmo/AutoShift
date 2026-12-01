/* Isolated developer test server only. Never points to the user's production database. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
 try{
 const page=await browser.newPage({viewport:{width:1680,height:1050}}),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.goto('http://127.0.0.1:8877');
 const panel=page.locator('.business-panel');
 await panel.getByRole('combobox',{name:'Loại lịch'}).selectOption('V1');
 await panel.getByRole('button',{name:'Phê duyệt V1',exact:true}).click();
 await panel.getByLabel('Người phê duyệt').fill('E2E Leader');
 await panel.getByRole('button',{name:'Phê duyệt V1 và tạo V2',exact:true}).click();
 await panel.locator('.bs-edit-hint').waitFor();
 await page.waitForFunction(()=>document.querySelector('.business-panel')?.getAttribute('aria-busy')==='false');
 const before=await (await page.request.get('http://127.0.0.1:8877/api/business/years/2028')).json();
 if(await panel.locator('tfoot tr').count()!==9)throw Error('Expected 9 aligned validation rows');
 await panel.locator('[data-employee="7"][data-day="2028-01-01"]').click();
 await panel.locator('.inline-code-editor').selectOption('OFF');
 await page.waitForFunction(()=>document.querySelector('.bs-preview')?.textContent.includes('Chưa hợp lệ'));
 if(!await panel.getByRole('button',{name:/Lưu thay đổi/}).isDisabled())throw Error('Invalid partial edit must not be saved');
 await panel.locator('[data-employee="10"][data-day="2028-01-01"]').click();
 await panel.locator('.inline-code-editor').selectOption('2');
 await page.waitForFunction(()=>[...document.querySelectorAll('.business-panel button')].some(b=>b.textContent.startsWith('Lưu thay đổi')&&!b.disabled));
 await panel.getByRole('button',{name:/Lưu thay đổi/}).click();
 await panel.getByRole('status').filter({hasText:'Đã lưu đổi ca'}).waitFor();
 const after=await (await page.request.get('http://127.0.0.1:8877/api/business/years/2028')).json();
 if(JSON.stringify(before)!==JSON.stringify(after))throw Error('V2 contaminated annual fairness');
 await page.reload();await panel.getByRole('combobox',{name:'Loại lịch'}).selectOption('V2');
 await page.waitForFunction(()=>document.querySelector('.business-panel [data-employee="10"][data-day="2028-01-01"] .original-code')?.textContent==='2');
 await page.screenshot({path:'artifacts/business_upgrade/browser-v2.png',fullPage:true});
 if(errors.length)throw Error(errors.join('\n'));
 fs.writeFileSync('artifacts/business_upgrade/browser-e2e.json',JSON.stringify({passed:true,errors,checks:9,approval:true,swap:true,direct_cell_edit:true,automatic_validation:true,invalid_partial_blocked:true,refresh_persistence:true,annual_fairness_isolation:true},null,2));
 console.log('PASS: approval, 9 checks, swap, reload persistence, annual fairness isolation');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
