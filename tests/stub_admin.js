(function(){
const iso = d=>d;
const sites=[{id:1,name:'DIC Yard',what_it_is:'rail yard',latitude:24.9,longitude:55.1,kind:'site',active:true},{id:2,name:'Fala Road',what_it_is:'road',latitude:25.0,longitude:55.2,kind:'site',active:true},{id:3,name:'AMIA',what_it_is:'x',latitude:24.5,longitude:54.6,kind:'site',active:true}];
const people=[{id:1,passport_name:'Taher Naseer Hlal',role:'Driver',status:'Active',code:'D1'},{id:2,passport_name:'Jaid Noor',role:'Driver',status:'Active',code:'D2'},{id:3,passport_name:'Momen Khan',role:'Driver',status:'Active',code:'D3'}];
const V=(id,n,cls,type,mm,site,drv)=>({id,number:n,class:cls,vehicle_type:type,make_model:mm,ownership:'Own',fleet_status:'In fleet',site_id:site,driver_id:drv});
const vehicles=[V(1,'21759 FF','3XL Truck','3XL Trailer','Sitrak C7H',1,1),V(2,'23349 FF','3XL Truck','3XL Trailer','Sitrak C7H',1,2),V(3,'29879 F','3XL Truck','3XL Trailer','Volvo FH',2,null),
 V(4,'45958 K','Six Wheel','Six Wheel','Sitrak C7H',3,3),V(5,'16349 J','Six Wheel','Six Wheel','UD Quester',3,null),V(6,'T-100','Trailer','Trailer','Schmitz',null,null),
 Object.assign(V(7,'99999 X','Six Wheel','Six Wheel','UD Quester',3,null),{fleet_status:'Out of fleet'})];
const pt=[[1,'Registration','vehicle',30],[2,'Insurance','vehicle',30],[3,'FNRC WB Ticket','vehicle',30],[4,'Masar Sharjah','vehicle',0],[5,'Landside Gate Pass','vehicle',10],[6,'Fujaira Permit','vehicle',30],[7,'Equipment Pass','vehicle',30],[8,'Airside Vehicle Pass','vehicle',30],[9,'Registered Trailer','vehicle',0],[10,'Aber Registered','vehicle',0],[11,'Tahseel Sharjah','vehicle',0],[12,'Sharjah RTA Reg','vehicle',0]].map(x=>({id:x[0],name:x[1],applies_to:x[2],warn_days:x[3]}));
const papers=[];let pid=1;
const P=(v,t,exp,ref)=>papers.push({id:pid++,vehicle_id:v,paper_type_id:t,expiry:exp,ref_no:ref||null,is_current:true,state:'Date',updated_at:'2026-12-01'});
P(1,1,'2027-03-12');P(1,2,'2026-12-20');P(1,3,'2027-05-01','FN-1001');P(1,4,null,'MZ-55'); papers[papers.length-1].state='Note'; papers[papers.length-1].note='MZ-55'; papers[papers.length-1].expiry=null;
P(2,1,'2026-11-30');P(2,2,'2027-02-02');P(4,1,'2027-08-08');P(4,2,'2027-08-09');
const N=(v,t,n)=>papers.push({id:pid++,vehicle_id:v,paper_type_id:t,expiry:null,note:n,is_current:true,state:'Note'});
P(1,5,'2026-12-12');P(1,6,'2027-01-20');P(1,7,'2027-06-01');P(1,8,'2026-12-30');N(1,9,'Yes');N(1,10,'Registered');N(1,11,'Paid');N(1,12,'RTA-77');
P(2,5,'2027-04-04');

const LN=['Ahmad Khan Asal Khan','Nebal Essam Aljbaee Nasr','Siddique Ullah Zarghoon Shah','Akhtar Muhammad Sarwar Khan','Ijaz Ul Haq Pir Mala Khan'];
for(let i=0;i<24;i++){ const id=20+i; people.push({id:100+i,passport_name:LN[i%5],role:'Driver',status:'Active',code:'D'+i});
 vehicles.push(V(id,(21000+i*137)+' FF','3XL Truck','3XL Trailer',i%2?'Sitrak C7H':'Volvo FH',(i%3)+1,100+i));
 P(id,1,'2027-01-'+String(6+i%20).padStart(2,'0'));P(id,2,'2027-02-06');P(id,3,'2027-01-09','11070'+(1000+i));
 papers.push({id:pid++,vehicle_id:id,paper_type_id:4,expiry:null,note:'70012345'+i,is_current:true,state:'Note'});
 P(id,5,'2026-12-'+String(11+i%15).padStart(2,'0'));P(id,6,'2027-10-01');papers.push({id:pid++,vehicle_id:id,paper_type_id:7,expiry:null,note:null,is_current:true,state:'NA'});
 papers.push({id:pid++,vehicle_id:id,paper_type_id:10,expiry:null,note:'Registered',is_current:true,state:'Note'});
 papers.push({id:pid++,vehicle_id:id,paper_type_id:11,expiry:null,note:'30701234'+i,is_current:true,state:'Note'});
 papers.push({id:pid++,vehicle_id:id,paper_type_id:12,expiry:null,note:'Registered',is_current:true,state:'Note'});
 papers.push({id:pid++,vehicle_id:id,paper_type_id:9,expiry:null,note:'Yes',is_current:true,state:'Note'});
 if(i<20){ const tid=200+i; const tv=V(tid,(31700+i)+' HIGH','Trailer','Trailer','Lowbed',(i%3)+1,null); tv.pulled_by_id=id; vehicles.push(tv); P(tid,1,'2027-03-0'+(1+i%9));P(tid,2,'2027-05-1'+(i%9));P(tid,6,'2027-08-20'); P(tid,3,'2027-02-14'); } }
const days=[{env:'live',vehicle_id:1,day:'2026-12-08',status:'Active',place:'Fala Road',activity:'Sand haul'},{env:'live',vehicle_id:2,day:'2026-12-08',status:'Maintenance',place:null,activity:null},{env:'live',vehicle_id:4,day:'2026-12-07',status:'Active',place:'AMIA',activity:null}];
/* made-up hired-in machines (so the Hired in page has something to show) */
const HV=(id,n,cls,type)=>Object.assign(V(id,n,cls,type,'Made-up',null,null),{ownership:'Hired in'});
vehicles.push(HV(500,'H-1','Equipment','Excavator'),HV(501,'H-2','Equipment','Roller'),HV(502,'H-3','Equipment','JCB'),HV(503,'H-4','Six Wheel','Six Wheel'),HV(504,'H-5','Other Vehicle','Water Tanker'));
const hire_terms=[500,501,502,503,504].map((v,i)=>({id:600+i,vehicle_id:v,supplier_id:1+i%2,monthly_rate:i<4?9000+i*500:null,operator:i%2?'With Operator':'Without operator',diesel_by:i<3?'FALA':'BCG',jack_hammer:false,start_date:'2026-10-01',end_date:null}));
const hire_postings=[500,501,502,503,504].map((v,i)=>({id:700+i,hire_terms_id:600+i,project_id:1+i%2,note:null}));
const projects=[{id:1,name:'TEST PROJECT A',site_id:1,status:'current'},{id:2,name:'TEST PROJECT B',site_id:2,status:'current'}];
const suppliers=[{id:1,name:'Supplier One'},{id:2,name:'Supplier Two'}];

const tsd=[]; { const mk=(pid,plate,type,owner,op,days)=>days.forEach(d=>tsd.push({project_id:pid,work_date:'2026-12-'+String(d).padStart(2,'0'),plate_text:plate,vehicle_id:null,machine_type:type,owner_text:owner,operator_text:op,hours:(d%7===6?null:(d%5===0?6:10)),diesel:(d%3===0?120:null),trips:type==='Six Wheel'?20+d%5:null,status_text:(d%7===6?'H':null)}));
  const D=[1,2,3,4,5,6,7,8,9,10,11,12];
  mk(1,'10001','Excavator','Fala','Test Operator A',D); mk(1,'10002','Excavator','Supplier One','Test Operator B',D); mk(1,'10003','Six Wheel','Fala','Test Operator C',D); mk(1,'10004','Six Wheel','Supplier Two','Test Operator D',D); mk(1,'10005','Bobcat','Supplier One','Test Operator E',D); mk(1,'10006','Roller','Fala','Test Operator F',D); mk(1,'10007','Water Tanker','Supplier Two','Test Operator G',D); mk(1,'Compactor','Compactor','Supplier One','',D); mk(1,'10008','3XL Truck','Fala','Test Operator H',D.slice(0,4));
  mk(2,'20001','Excavator','Supplier One','Test Operator I',D.slice(0,6)); mk(2,'20002','Grader','Fala','Test Operator J',D.slice(0,6)); }
const T={timesheet_days:tsd,vehicles,people,sites,paper_types:pt,papers,loc_days:days,loc_options:[],loc_boxes:[],hire_terms,hire_terms_open:hire_terms,hire_postings,projects,suppliers,app_users:[{id:'u',role:'admin'}]};
function qb(t){ let rows=(T[t]||[]).slice(), single=false;
  const b={select(){return b},eq(c,v){rows=rows.filter(r=>r[c]===v);return b},in(c,a){rows=rows.filter(r=>a.includes(r[c]));return b},not(c,o,v){rows=rows.filter(r=>r[c]!==v);return b},gte(c,v){rows=rows.filter(r=>r[c]>=v);return b},lte(c,v){rows=rows.filter(r=>r[c]<=v);return b},order(c,o){const asc=!o||o.ascending!==false;rows.sort((x,y)=>(x[c]<y[c]?-1:x[c]>y[c]?1:0)*(asc?1:-1));return b},range(a,z){rows=rows.slice(a,z+1);return b},limit(n){rows=rows.slice(0,n);return b},maybeSingle(){single=true;return b},
   insert(){return b},update(){return b},upsert(){return b},delete(){return b},
   then(res,rej){ return Promise.resolve({data:single?(rows[0]||null):rows,error:null}).then(res,rej); } }; return b; }
const client={from:qb,rpc:async()=>({data:null,error:null}),auth:{getSession:async()=>({data:{session:{user:{id:'u'}}}}),getUser:async()=>({data:{user:{id:'u',email:'aiyas@falagroup.com',user_metadata:{}}}}),signOut:async()=>({}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}})}};
window.supabase={createClient:()=>client};
})();
