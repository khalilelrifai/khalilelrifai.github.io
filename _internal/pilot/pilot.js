"use strict";
const $ = id => document.getElementById(id);
let serviceNames;
let sourceNames;
const jobs = $("job-form");
const fields = ["reference","revision","day","service","source","municipality","stage","dispatch","advertised_start","quoted","collected","tax","tax_paid","approach_km","total_km","travel_min","onsite_min","processing","labour","fuel","vehicle","equipment","other","pilot","eligible","scope_honoured","quote_accepted"];
const flags = ["pilot","eligible","scope_honoured","quote_accepted"];
const measurement = ["advertised_start","quoted","collected","tax_paid","approach_km","total_km","processing","labour","fuel","vehicle","equipment","other"];
const observations = [...measurement.filter(key=>key!=="advertised_start"), "travel_min", "onsite_min"];
const currency = new Intl.NumberFormat("en-CA",{style:"currency",currency:"CAD"});
const money = value => value === null ? "Pending receipt tax" : currency.format(value/100);
const element = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
function appendOption(select, value, label) {
  const item = element("option",label);
  item.value=value;
  select.append(item);
}
function numberField(parent, name, label, step) {
  const container=element("label",label);
  const input=element("input");
  Object.assign(input,{name,type:"number",min:"0",step,inputMode:step==="1"?"numeric":"decimal"});
  container.append(input);
  parent.append(container);
}
for (const city of ["Mississauga","Brampton","Toronto","Oakville","Milton","Burlington","Vaughan","Halton Hills","Other authorized"]) appendOption($("municipality"),city,city);
for (const [name,label] of [
  ["advertised_start","Advertised starting price before tax (if applicable)"],["quoted","Agreed or quoted total"],["collected","Amount collected"],["tax_paid","Receipt tax amount"],
  ["approach_km","Approach road km"],["total_km","Total fleet km"],["travel_min","Travel minutes"],["onsite_min","On-site minutes"]
]) numberField($("receipt"),name,label,name.endsWith("_min")?"1":"0.01");
const taxLabel=element("label","Receipt tax treatment");
const taxSelect=element("select");
taxSelect.name="tax";
for (const [k,l] of [["unverified","Unverified"],["added","Tax added"],["included","Tax included"],["none","No tax charged"]]) appendOption(taxSelect,k,l);
taxLabel.append(taxSelect);
$("receipt").prepend(taxLabel);
for (const [name,label] of [["processing","Payment processing"],["labour","Labour"],["fuel","Fuel"],["vehicle","Vehicle excluding fuel"],["equipment","Equipment and consumables"],["other","Other variable expenses"]]) numberField($("cost-fields"),name,label,"0.01");
let setup;
function requireCompletedFields() {
  const complete=jobs.elements.stage.value==="completed";
  for (const key of observations) jobs.elements[key].required=complete && key!=="tax_paid";
  jobs.elements.quoted.required=complete || jobs.elements.stage.value==="accepted";
}
async function request(path, body) {
  const options = body ? {method:"POST",headers:{"Content-Type":"application/json","X-ABR-Token":setup.token},body:JSON.stringify(body)} : {};
  const response=await fetch(path,options);
  if (!response.headers.get("content-type")?.includes("application/json")) throw Error("The secure local connection is unavailable.");
  const result=await response.json();
  if (!response.ok) throw Error(result.error || "Request failed.");
  return result;
}
function resetJob() {
  jobs.reset();
  jobs.elements.revision.value="0";
  jobs.elements.reference.value="ABR-"+Array.from(crypto.getRandomValues(new Uint8Array(5)),byte=>byte.toString(16).padStart(2,"0")).join("").toUpperCase();
  jobs.elements.day.value=setup.day;
  requireCompletedFields();
  $("job-status").textContent="";
}
function loadJob(row) {
  for (const name of fields) {
    const input=jobs.elements[name];
    if (flags.includes(name)) input.checked=row[name];
    else input.value=row[name] === null ? "" : measurement.includes(name) ? (row[name]/100).toFixed(2) : row[name];
  }
  $("job-status").textContent="Editing "+row.reference;
  requireCompletedFields();
  jobs.elements.stage.focus();
  jobs.scrollIntoView({block:"start"});
}
function listItem(parent, title, detail, warning=false) {
  const n=element("div",undefined,"item");
  n.append(element("strong",title),element("p",detail,warning?"warn":undefined));
  parent.append(n);
  return n;
}
function metric(parent,value,label) {
  const n=element("article");
  n.append(element("strong",value),element("span",label));
  parent.append(n);
}
function render(result) {
  const a=result.totals;
  const actual=$("actual");
  actual.replaceChildren();
  const km = value => value === null ? "—" : value.toFixed(1);
  for (const [value,label] of [[a.completed,"Completed jobs"],[money(a.revenue),"Pre-tax revenue with verified receipt tax"],
    [money(a.cost),"Variable costs for completed jobs"],[money(a.contribution),"Contribution with verified receipt tax"],
    [a.margin===null?"—":a.margin+"%","Contribution margin"],[km(a.approach),"Average approach km"],[km(a.fleet),"Average fleet km"],
    [km(a.duration),"Average travel + on-site min"],[a.over,"Above modeled cost ceiling"],[a.negative,"Negative contribution"]]) metric(actual,value,label);
  $("actual-note").textContent=a.completed? a.verified_tax+" of "+a.completed+" completed jobs have verified receipt tax. Revenue and contribution use those jobs only." : "No completed jobs match these filters.";
  const services=$("services");
  services.replaceChildren();
  const max=Math.max(1,...result.services.map(s=>s.completed));
  for (const s of result.services) {
    const item=listItem(services,serviceNames[s.key],s.completed+" completed · contribution "+money(s.contribution)+" · "+(s.margin===null?"—":s.margin+"% margin"));
    const chart=element("progress");
    chart.max=max;
    chart.value=s.completed;
    chart.setAttribute("aria-label",serviceNames[s.key]+" completed jobs, "+s.completed);
    item.append(chart);
  }
  const limits=$("limits");
  limits.replaceChildren();
  if (!result.stopping.length) limits.append(element("p","No pilot window configured. Baseline entry is available.","muted"));
  for (const s of result.stopping) listItem(limits,s.period+" · "+serviceNames[s.service],s.state+" · "+s.completed+" / 20 completed"+(s.reasons.length?" · "+s.reasons.join(" · "):""),s.reasons.length>0);
  const breakdown=$("breakdown");
  breakdown.replaceChildren();
  for (const [name,rows] of [["Municipalities",result.municipalities],["Offer periods",result.periods],["Acquisition sources",result.sources]]) {
    breakdown.append(element("h3",name));
    for (const row of rows.filter(x=>x.enquiries)) {
      const label = name === "Acquisition sources" ? sourceNames[row.key] : row.key;
      listItem(breakdown,label,row.accepted+" accepted · "+row.completed+" completed · "+money(row.contribution)+" contribution");
    }
    if (!rows.some(x=>x.enquiries)) breakdown.append(element("p","No matching records.","muted"));
  }
  const funnel=$("funnel");
  funnel.replaceChildren();
  const dl=element("dl");
  for (const [name,value] of [["Pricing-page views",result.traffic.views],["Phone clicks",result.traffic.phone],["SMS clicks",result.traffic.sms],
    ["Confirmed enquiries",a.enquiries],["Accepted quotations",a.accepted],["Completed jobs",a.completed]]) dl.append(element("dt",name),element("dd",value??"Not recorded"));
  funnel.append(dl);
  const models=$("models");
  models.replaceChildren();
  for (const [k,m] of Object.entries(result.models)) {
    const service=result.services.find(s=>s.key===k);
    const avg=service.verified_tax?money(Math.round(service.contribution/service.verified_tax)):"No verified jobs";
    listItem(models,serviceNames[k],"Expected "+money(m.expected)+" · high-cost "+money(m.high)+" · modeled cost ceiling "+money(m.ceiling)+" · actual average "+avg);
  }
  const records=$("records");
  records.replaceChildren();
  if (!result.jobs.length) records.append(element("p","No job records match these filters.","muted"));
  for (const row of result.jobs) {
    const item=element("div",undefined,"item record");
    const open=element("button",row.reference,"secondary");
    open.type="button";
    open.addEventListener("click",()=>loadJob(row));
    item.append(open,element("span",row.day+" · "+serviceNames[row.service]+" · "+row.stage));
    if (row.stage==="completed") item.append(element("strong",money(row.profit)));
    if (row.flags.length) item.append(element("span",row.flags.join(" · "),"warn"));
    records.append(item);
  }
}
async function refresh() {
  $("error").hidden=true;
  try { render(await request("/internal/dashboard?"+new URLSearchParams(new FormData($("filters"))))); }
  catch(error) { $("error").textContent=error.message; $("error").hidden=false; }
}
$("filters").addEventListener("submit",event=>{event.preventDefault();refresh();});
$("new-job").addEventListener("click",resetJob);
jobs.elements.stage.addEventListener("change",requireCompletedFields);
jobs.addEventListener("submit",async event=>{
  event.preventDefault();
  const body=Object.fromEntries(fields.map(k=>[k,flags.includes(k)?jobs.elements[k].checked:jobs.elements[k].value]));
  try {
    const result=await request("/internal/jobs",body);
    resetJob();
    $("job-status").textContent="Saved "+result.reference;
    refresh();
  } catch(error) { $("job-status").textContent=error.message; }
});
$("traffic-form").addEventListener("submit",async event=>{
  event.preventDefault();
  try {
    await request("/internal/traffic",Object.fromEntries(new FormData(event.currentTarget)));
    $("traffic-status").textContent="Website totals saved.";
    refresh();
  } catch(error) { $("traffic-status").textContent=error.message; }
});
(async()=>{
  try {
    setup=await request("/internal/setup");
    serviceNames=setup.service_names;
    sourceNames=setup.sources;
    for (const [key,label] of Object.entries(serviceNames)) {
      appendOption($("service-filter"),key,label);
      appendOption($("entry-service"),key,label);
    }
    for (const [key,label] of Object.entries(sourceNames)) appendOption($("entry-source"),key,label);
    $("end").value=setup.day;
    const start=new Date(setup.day+"T00:00:00Z");
    start.setUTCDate(start.getUTCDate()-13);
    $("start").value=start.toISOString().slice(0,10);
    for (const p of setup.periods) appendOption($("period-filter"),p.id,p.id+" · "+p.start+" to "+p.end);
    $("traffic-form").elements.day.value=setup.day;
    resetJob();
    await refresh();
  } catch(error) { $("error").textContent=error.message; $("error").hidden=false; }
  finally {
    $("boot-status").hidden=true;
    $("main").hidden=false;
    $("pilot-footer").hidden=false;
  }
})();
