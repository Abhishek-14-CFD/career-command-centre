import { chromium } from "playwright";
const baseURL=process.env.BASE_URL||"http://127.0.0.1:4173",errors=[];
const dims=(v)=>({role_alignment:v,industrial_engineering_relevance:v,data_ai_exposure:v,student_compatibility:v,career_value:v});
const fixtureJobs=[
 {id:"fixture-remote",title:"Working Student Supply Chain Analyst",company:"Example Industries",location:"Germany · Remote",track:"A",work_mode:"100% remote",summary:"Supply chain analytics support.",url:"https://careers.example.com/jobs/remote-analyst",verified_at:"2027-01-02",source_checked_at:"2027-01-02",source_domain:"careers.example.com",source_evidence:"Employer careers page and vacancy details directly reviewed.",official_source_verified:true,fit_score:4,fit_breakdown:dims(4),fit_rationale:"Direct supply-chain analytics fit with student-compatible scope.",confidence:"high",gates:{paid:"pass",student_eligible:"pass",language:"pass",work_mode:"pass",hours:"pass",not_applied_or_excluded:"pass"},skills:["Supply chain","Python"],lane:"ready"},
 {id:"fixture-hybrid",title:"Working Student Procurement Analyst",company:"Example Industries",location:"Hamburg",track:"B",work_mode:"Hybrid · Hamburg",summary:"Procurement data support.",url:"https://careers.example.com/jobs/hybrid-procurement",verified_at:"2027-01-02",source_checked_at:"2027-01-02",source_domain:"careers.example.com",source_evidence:"Employer careers page and vacancy details directly reviewed.",official_source_verified:true,commute_evidence:"Hamburg office; commute feasibility must be assessed against the stated work pattern.",fit_score:3,fit_breakdown:{role_alignment:3,industrial_engineering_relevance:3,data_ai_exposure:3,student_compatibility:3,career_value:3},fit_rationale:"Relevant procurement scope with moderate data exposure.",confidence:"high",gates:{paid:"pass",student_eligible:"pass",language:"pass",work_mode:"pass",hours:"pass",not_applied_or_excluded:"pass"},skills:["Procurement","Analytics"],lane:"ready"}
];
const browser=await chromium.launch({headless:true});
try{for(const v of [{name:"desktop",width:1440,height:900},{name:"tablet",width:820,height:900},{name:"mobile",width:390,height:844}]){
 const page=await browser.newPage({viewport:{width:v.width,height:v.height},reducedMotion:"reduce"});
 page.on("pageerror",e=>errors.push(v.name+" page error: "+e.message));page.on("console",m=>{if(m.type()==="error")errors.push(v.name+" console: "+m.text());});page.on("requestfailed",r=>errors.push(v.name+" request failed: "+r.url()));
 await page.route("**/data.json*",async route=>{const response=await route.fetch();const data=await response.json();data.ready_to_review=fixtureJobs;await route.fulfill({response,body:JSON.stringify(data)});});
 const response=await page.goto(baseURL,{waitUntil:"networkidle"});if(!response?.ok())throw Error(v.name+": HTTP failure");await page.waitForFunction(()=>document.querySelector("#health")?.textContent!=="Checking…");
 if(await page.locator(".nav button").count()!==6)throw Error(v.name+": expected six navigation items");
 for(const id of ["today","jobs","applications","projects","skills","german"]){await page.locator('.nav button[data-page="'+id+'"]').click();if(!(await page.locator("#"+id).isVisible()))throw Error(v.name+": page not visible "+id);}
 await page.locator('.nav button[data-page="jobs"]').click();
 await page.locator("#jobSearch").fill("supply chain");await page.locator("#trackFilter").selectOption("A");await page.locator("#laneFilter").selectOption("ready");
 if(await page.locator("#jobList .job").count()!==1)throw Error(v.name+": remote job fixture/filter failed");
 const card=page.locator("#jobList .job").first();
 for(const text of ["Source checked 2027-01-02","Official source verified","Direct supply-chain analytics fit","Employer careers page"])if(!(await card.innerText()).includes(text))throw Error(v.name+": job evidence missing "+text);
 await page.locator("#trackFilter").selectOption("all");await page.locator("#jobSearch").fill("");
 if(await page.locator("#jobList .job").count()!==2)throw Error(v.name+": hybrid job fixture/filter failed");
 await page.locator('#jobList input[data-compare="fixture-remote"]').check();await page.locator('#jobList input[data-compare="fixture-hybrid"]').check();
 if(await page.locator("#compareBtn").isDisabled())throw Error(v.name+": comparison did not enable for two jobs");
 await page.locator("#compareBtn").click();if(!(await page.locator("#comparison .card").isVisible()))throw Error(v.name+": comparison panel did not render");
 await page.locator('.nav button[data-page="applications"]').click();
 if((await page.locator("#appQuality").innerText()).trim()!=="First-pass mailbox review · not reconciled")throw Error(v.name+": first-pass status incorrect");
 for(const [id,value] of [["#appTotal","46"],["#appWaiting","19"],["#appRejected","15"]])if((await page.locator(id).innerText()).trim()!==value)throw Error(v.name+": first-pass aggregate missing "+id);
 for(const id of ["#appInterviews","#appInterviewsDetail","#appOffers"])if((await page.locator(id).innerText()).trim()!=="—")throw Error(v.name+": unverified interview/offer count exposed "+id);
 const chartText=await page.locator("#appChart").innerText();for(const label of ["Waiting","Sent · no reply","Rejected","19","12","15"])if(!chartText.includes(label))throw Error(v.name+": first-pass distribution missing "+label);
 if((await page.locator("#applicationStatus").textContent()).trim()!=="First-pass snapshot")throw Error(v.name+": overview application status inconsistent");
 await page.locator('.nav button[data-page="projects"]').click();if(await page.locator("#projectList .project").count()!==5)throw Error(v.name+": expected five projects");if((await page.locator("#projectRecordCount").innerText()).trim()!=="5")throw Error(v.name+": project count is not data-driven");
 await page.locator('#projectList [data-project="northstar"]').click();if(!(await page.locator("#projectDetail").isVisible()))throw Error(v.name+": project detail did not open");await page.locator("#backProjects").click();if(!(await page.locator("#projectList").isVisible()))throw Error(v.name+": back navigation failed");
 await page.locator('.nav button[data-page="german"]').click();if(!(await page.locator("#germanHistory").innerText()).toLowerCase().includes("not yet recorded"))throw Error(v.name+": German empty state missing");
 const o=await page.evaluate(()=>({body:document.documentElement.scrollWidth,viewport:document.documentElement.clientWidth}));if(o.body>o.viewport+1)throw Error(v.name+": horizontal overflow "+JSON.stringify(o));await page.close();
 }if(errors.length)throw Error(errors.join("\n"));console.log("Dashboard regression tests passed: populated remote/hybrid job cards, source evidence and freshness, fit rationale, filters, two-role comparison, six sections, first-pass aggregate application metrics, project navigation, German empty state, reduced motion and responsive overflow.");
}finally{await browser.close();}
