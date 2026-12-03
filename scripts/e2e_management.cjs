/* Real UI operations on a fresh synthetic fixture, including the extracted pages. */
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {base,verifyFixture}=require('./e2e_environment.cjs');
const fs=require('fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH||undefined});
 const page=await browser.newPage({viewport:{width:1680,height:1050}}),errors=[],warnings=[];
 page.on('pageerror',e=>errors.push(String(e)));
 page.on('console',message=>{if(message.type()==='error')errors.push(message.text());if(message.type()==='warning')warnings.push(message.text())});
 page.on('response',response=>{if(response.status()>=500)errors.push(response.status()+' '+response.url())});
 const get=async path=>{const response=await page.request.get(base+'/api'+path);if(!response.ok())throw Error(await response.text());return response.json()};
 try{
  await verifyFixture(page);
  await page.goto(base+'/employees');
  const row=page.locator('.page-content>.data-table tbody tr').filter({hasText:'Test 7'});
  await row.getByRole('button',{name:'Chỉnh sửa',exact:true}).click();
  const employeeDialog=page.getByRole('dialog',{name:'Nhân sự và quyền ca trong tháng'});
  await employeeDialog.getByLabel('Họ tên',{exact:true}).fill('Test 7 Updated');
  await employeeDialog.getByRole('button',{name:'Lưu cho tháng đang chọn',exact:true}).click();
  await page.locator('.page-content>.data-table').getByText('Test 7 Updated',{exact:true}).waitFor();
  await page.reload();await page.getByText('Test 7 Updated',{exact:true}).first().waitFor();
  const historical=await get('/months/1/calendar');
  if(historical.employees.find(e=>e.id===7).name!=='Test 7')throw Error('Current staff edit overwrote the historical snapshot');

  await page.locator('.sidebar a[href="/requests"]').click();
  await page.getByRole('button',{name:'Thêm / nhập hàng loạt',exact:true}).click();
  const requestDialog=page.getByRole('dialog',{name:'Khai báo yêu cầu / nhập hàng loạt'});
  await requestDialog.locator('.el-select__wrapper').first().click();
  await page.getByRole('option',{name:'7 · Test 7 Updated',exact:true}).click();
  await requestDialog.locator('input[type=date]').nth(0).fill('2028-01-07');
  await requestDialog.locator('input[type=date]').nth(1).fill('2028-01-07');
  await requestDialog.locator('.el-select__wrapper').nth(1).click();await page.getByRole('option',{name:'BKD',exact:true}).click();
  await requestDialog.getByLabel('Lý do',{exact:true}).fill('E2E mandatory request');
  await requestDialog.getByRole('button',{name:'Lưu yêu cầu',exact:true}).click();
  await page.getByRole('cell',{name:'E2E mandatory request',exact:true}).waitFor();
  const requests=await get('/requests');
  if(!requests.some(r=>r.employee_id===7&&r.day==='2028-01-07'&&r.code==='BKD'&&r.status==='APPROVED'))throw Error('Request UI did not persist the expected input');

  await page.getByRole('tab',{name:'Nguyện vọng mềm',exact:true}).click();
  const soft=page.locator('.inline-form');await soft.locator('.el-select__wrapper').first().click();
  await page.getByRole('option',{name:'Test 8',exact:true}).click();
  await soft.locator('input[type=date]').fill('2028-01-09');
  await Promise.all([page.waitForResponse(r=>r.url().endsWith('/api/preferences')&&r.request().method()==='GET'),soft.getByRole('button',{name:'Lưu',exact:true}).click()]);
  if(!(await get('/preferences')).some(p=>p.employee_id===8&&p.day==='2028-01-09'&&p.kind==='PREFER_OFF'))throw Error('Preference UI did not persist');

  await page.locator('.sidebar a[href="/rules"]').click();
  await page.getByRole('heading',{name:/Rule profile/}).waitFor();
  const oldRules=(await get('/months/1/rules')).profile.id;
  await page.getByRole('button',{name:'Lưu revision quy tắc',exact:true}).click();
  await page.waitForFunction(id=>document.querySelector('h2')?.textContent.includes('#'+id)===false,oldRules);
  if((await get('/months/1/rules')).profile.id===oldRules)throw Error('Rules save did not create its immutable profile');
  await page.locator('label').filter({hasText:'Ngày lễ (YYYY-MM-DD, mỗi dòng một ngày)'}).locator('textarea').fill('2028-01-05');
  await Promise.all([page.waitForResponse(r=>r.url().endsWith('/configuration')&&r.request().method()==='PUT'&&r.ok()),page.getByRole('button',{name:'Lưu cấu hình tháng',exact:true}).click()]);
  if(!(await get('/months/1/inputs')).days.find(d=>d.date==='2028-01-05').holiday)throw Error('Current holiday input did not persist');
  if((await get('/months/1/calendar')).days.find(d=>d.date==='2028-01-05').holiday)throw Error('Holiday input leaked into a historical snapshot');

  await page.locator('.sidebar a[href="/history"]').click();await page.getByRole('heading',{name:'Phiên bản và lần chạy Solver'}).waitFor();
  await page.getByRole('button',{name:'Xem lịch',exact:true}).first().click();
  const panel=page.locator('.business-panel');await panel.getByRole('button',{name:'Lập V1 / REPAIR',exact:true}).click();
  const jobDialog=page.getByRole('dialog',{name:'Chạy REPAIR'});
  await jobDialog.locator('input[role=spinbutton]').first().fill('60');
  const before=(await get('/months/1/calendar')).versions.length;
  await jobDialog.getByRole('button',{name:'Bắt đầu Solver',exact:true}).click();
  await page.locator('.job-strip').getByRole('button',{name:'Hủy job',exact:true}).click();
  await page.waitForFunction(async()=>{const jobs=await(await fetch('/api/jobs')).json();return jobs[0]?.status==='CANCELLED'});
  if((await get('/months/1/calendar')).versions.length!==before)throw Error('Cancelled solver left a partial candidate version');

  await panel.getByRole('combobox',{name:'Loại lịch'}).selectOption('V0');
  const [download]=await Promise.all([page.waitForEvent('download'),panel.getByRole('link',{name:'Xuất Excel V0',exact:true}).click()]);
  if(!download.suggestedFilename().endsWith('.xlsx'))throw Error('Historical download is not an Excel workbook');
  await page.reload();await page.locator('.business-panel').waitFor();
  fs.mkdirSync('artifacts/refactor',{recursive:true});await page.screenshot({path:'artifacts/refactor/management-browser.png',fullPage:true});
  fs.writeFileSync('artifacts/refactor/management-browser.json',JSON.stringify({errors,warnings,checks:['current staff edit','historical staff preserved','hard request','soft preference','rule revision','current holiday vs historical','history navigation','UI repair cancellation','Excel download','reload']},null,2));
  if(errors.length)throw Error(errors.join('\n'));
  console.log(JSON.stringify({status:'PASS',checks:10,consoleErrors:errors.length,warnings}));
 }catch(error){
  fs.mkdirSync('artifacts/refactor',{recursive:true});await page.screenshot({path:'artifacts/refactor/management-failure.png',fullPage:true});
  console.error(JSON.stringify({errors,warnings,banners:await page.locator('.error-banner,.el-message--error').allTextContents()}));throw error
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exit(1)});
