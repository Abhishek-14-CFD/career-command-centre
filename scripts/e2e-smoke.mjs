import { chromium } from "playwright";
const baseURL=process.env.BASE_URL||"http://127.0.0.1:4173",errors=[];
const browser=await chromium.launch({headless:true});
try{for(const v of [{name:"desktop",width:1440,height:900},{name:"tablet",width:820,height:900},{name:"mobile",width:390,height:844}]){
 const page=await browser.newPage({viewport:{width:v.width,height:v.height},reducedMotion:"reduce"});
 page.on("pageerror",e=>errors.push(v.name+" page error: "+e.message));page.on("console",m=>{if(m.type()==="error")errors.push(v.name+" console: "+m.text());});page.on("requestfailed",r=>errors.push(v.name+" request failed: "+r.url()));
 const response=await page.goto(baseURL,{waitUntil:"networkidle"});if(!response?.ok())throw Error(v.name+": HTTP failure");await page.waitForFunction(()=>document.querySelector("#health")?.textContent!=="Checking…");
 if(await page.locator(".nav button").count()!==6)throw Error(v.name+": expected six navigation items");
 for(const id of ["today","jobs","applications","projects","skills","german"]){await page.locator('.nav button[data-page="'+id+'"]').click();if(!(await page.locator("#"+id).isVisible()))throw Error(v.name+": page not visible "+id);}
 await page.locator('.nav button[data-page="jobs"]').click();await page.locator("#jobSearch").fill("supply chain");await page.locator("#trackFilter").selectOption("A");await page.locator("#laneFilter").selectOption("verify");if(!(await page.locator("#compareBtn").isDisabled()))throw Error(v.name+": comparison should be disabled with no eligible roles");
 await page.locator('.nav button[data-page="applications"]').click();if((await page.locator("#appQuality").innerText()).trim()!=="Private reconciliation pending")throw Error(v.name+": privacy status incorrect");
 for(const id of ["#appTotal","#appRejected","#appInterviews","#appInterviewsDetail","#appOffers"])if((await page.locator(id).innerText()).trim()!=="—")throw Error(v.name+": unreconciled count exposed "+id);
 if((await page.locator("#applicationStatus").innerText()).trim()!=="Reconciliation pending")throw Error(v.name+": overview application status inconsistent");
 await page.locator('.nav button[data-page="projects"]').click();if(await page.locator("#projectList .project").count()!==5)throw Error(v.name+": expected five projects");if((await page.locator("#projectRecordCount").innerText()).trim()!=="5")throw Error(v.name+": project count is not data-driven");
 await page.locator('#projectList [data-project="northstar"]').click();if(!(await page.locator("#projectDetail").isVisible()))throw Error(v.name+": project detail did not open");await page.locator("#backProjects").click();if(!(await page.locator("#projectList").isVisible()))throw Error(v.name+": back navigation failed");
 await page.locator('.nav button[data-page="german"]').click();if(!(await page.locator("#germanHistory").innerText()).toLowerCase().includes("not yet recorded"))throw Error(v.name+": German empty state missing");
 const o=await page.evaluate(()=>({body:document.documentElement.scrollWidth,viewport:document.documentElement.clientWidth}));if(o.body>o.viewport+1)throw Error(v.name+": horizontal overflow "+JSON.stringify(o));await page.close();
 }if(errors.length)throw Error(errors.join("\n"));console.log("Dashboard regression tests passed: 3 viewports, 6 sections, filters, application withholding, data-driven project count, project detail/back navigation, German empty state, reduced motion and overflow.");
}finally{await browser.close();}
