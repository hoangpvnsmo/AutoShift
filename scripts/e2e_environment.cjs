/* All browser tests share an explicitly isolated localhost server. */
const base=process.env.AUTOSHIFT_E2E_URL||'http://127.0.0.1:8880';
const url=new URL(base);
if(!['127.0.0.1','localhost'].includes(url.hostname)||url.port!=='8880')throw Error('E2E requires the isolated localhost port 8880');
async function verifyFixture(page){
 const response=await page.request.get(base+'/api/health');
 if(!response.ok())throw Error(await response.text());
 const health=await response.json();
 if(!['e2e_reopen_','replan_e2e_','admin_support_e2e_'].some(prefix=>health.database.includes(prefix)))throw Error('Refusing to use a non-fixture database');
}
module.exports={base,verifyFixture};
