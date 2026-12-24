"""Generate the Postman collection from explicit cases; no network calls."""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
def event(kind, script):
    return {"listen":kind,"script":{"type":"text/javascript","exec":script.strip().splitlines()}}
def item(name,method,path,codes,*,data=None,params=None,assertions="",own=False,create=False):
    code_list=json.dumps(codes)
    base_test=f"""
const j=pm.response.json();
const codes={code_list};
pm.test("JSON responseCode", () => pm.expect(codes).to.include(Number(j.responseCode)));
pm.test("HTTP and JSON recorded separately", () => pm.expect([200,Number(j.responseCode)]).to.include(pm.response.code));
console.log(JSON.stringify({{case:pm.info.requestName,http:pm.response.code,responseCode:Number(j.responseCode)}}));
"""
    if own:
        pre="""
if (pm.collectionVariables.get("allow_write") !== "true" || pm.collectionVariables.get("private_recovery_ready") !== "true" || pm.collectionVariables.get("global_stateful_clearance") !== "true") pm.execution.skipRequest();
if (pm.collectionVariables.get("allow_write") === "true") {
"""
        if create:
            pre+="""
  const fixtureId=pm.variables.get("fixture_nonce");
  if (pm.collectionVariables.get("private_recovery_ready") !== "true" ||
      !/^[0-9a-f]{32}$/.test(fixtureId || "") ||
      pm.variables.get("fixture_email") !== "qa-pm-"+fixtureId+"@example.invalid" ||
      pm.variables.get("fixture_password") !== "QAf-"+fixtureId+"!" ||
      pm.variables.get("fixture_state") !== "prepared:"+fixtureId) {
    pm.execution.skipRequest();
  } else {
    pm.variables.set("fixture_state","pending:"+fixtureId);
  }
"""
        expected_state = "pending" if create else ("deleted" if name.startswith("API-025b") else "login_absent" if name.startswith("API-025c") else "owned")
        pre+="""
  const id=pm.variables.get("fixture_nonce");
  const email=pm.variables.get("fixture_email");
  const pass=pm.variables.get("fixture_password");
  const state=pm.variables.get("fixture_state");
  if (!/^[0-9a-f]{32}$/.test(id || "") ||
      email !== "qa-pm-"+id+"@example.invalid" ||
      pass !== "QAf-"+id+"!" ||
      state !== """+json.dumps(expected_state+":")+"""+id) {
    pm.execution.skipRequest();
  }
}
"""
        if name.startswith("API-025a"):
            pre+="""
if (pm.collectionVariables.get("allow_write")==="true" && pm.collectionVariables.get("private_recovery_ready")==="true" &&
    pm.collectionVariables.get("global_stateful_clearance")==="true" &&
    pm.variables.get("fixture_state")==="owned:"+pm.variables.get("fixture_nonce")) {
  pm.variables.set("fixture_state","delete_pending:"+pm.variables.get("fixture_nonce"));
}
"""
        if create:
            assertions+="""
if ([200,201].includes(pm.response.code) && Number(j.responseCode)===201 &&
    typeof j.message==='string' && j.message.toLowerCase().includes("created")) {
  pm.variables.set("fixture_state","owned:"+pm.variables.get("fixture_nonce"));
}
"""
        elif name.startswith("API-025a"):
            assertions+="""
if (pm.response.code===200 && Number(j.responseCode)===200 &&
    typeof j.message==='string' && j.message.toLowerCase().includes("deleted")) {
  pm.variables.set("fixture_state","deleted:"+pm.variables.get("fixture_nonce"));
}
"""
        elif name.startswith("API-025b"):
            assertions+="""
if ([200,404].includes(pm.response.code) && Number(j.responseCode)===404 &&
    typeof j.message==='string' && j.message.toLowerCase().includes("not found")) {
  pm.variables.set("fixture_state","login_absent:"+pm.variables.get("fixture_nonce"));
}
"""
        elif name.startswith("API-025c"):
            assertions+="""
if ([200,404].includes(pm.response.code) && Number(j.responseCode)===404 && !j.user) {
  pm.variables.set("fixture_state","both_absent:"+pm.variables.get("fixture_nonce"));
  ["fixture_email","fixture_password","fixture_nonce","fixture_state"].forEach(k=>pm.variables.unset(k));
}
"""
    else:
        pre='pm.variables.set("unknown_email","qa-unknown-"+pm.variables.replaceIn("{{$guid}}")+"@example.invalid");'
    raw="{{base_url}}"+path
    url={"raw":raw,"host":["{{base_url}}"],"path":path.lstrip("/").split("/")}
    if params:
        url["query"]=[{"key":k,"value":v} for k,v in params.items()]
        url["raw"] += "?" + "&".join(f"{k}={v}" for k,v in params.items())
    req={"method":method,"header":[{"key":"Accept","value":"application/json"}],"url":url}
    if data is not None:
        req["body"]={"mode":"urlencoded","urlencoded":[{"key":k,"value":v,"type":"text"} for k,v in data.items()]}
    return {"name":name,"event":[event("prerequest",pre),event("test",base_test+assertions)],"request":req,"response":[]}
products_schema='pm.test("Products list and fields",()=>{pm.expect(j.products).to.be.an("array");j.products.forEach(p=>{pm.expect(p).to.include.keys("id","name","price","brand","category");});});'
message_contains=lambda word:f'pm.test("Expected message",()=>pm.expect(j.message.toLowerCase()).to.include({json.dumps(word)}));'
public=[
 item("API-001 Products catalog","GET","/api/productsList",[200],assertions=products_schema+'pm.test("Nonempty and unique IDs",()=>{pm.expect(j.products.length).above(0);pm.expect(new Set(j.products.map(p=>p.id)).size).eq(j.products.length);});'),
 item("API-002 Unsupported product POST","POST","/api/productsList",[405],assertions=message_contains("not supported")),
 item("API-003 Brands catalog","GET","/api/brandsList",[200],assertions='pm.test("Brands and unique IDs",()=>{pm.expect(j.brands).to.be.an("array").that.is.not.empty;j.brands.forEach(b=>{pm.expect(b.id).to.be.a("number");pm.expect(b.brand).to.be.a("string");});pm.expect(new Set(j.brands.map(b=>b.id)).size).eq(j.brands.length);});'),
 item("API-004 Unsupported brand PUT","PUT","/api/brandsList",[405],assertions=message_contains("not supported")),
]
for i,term in enumerate(["top","tshirt","jean"],5):
    public.append(item(f"API-{i:03d} Search {term}","POST","/api/searchProduct",[200],data={"search_product":term},assertions=products_schema+f'pm.test("Nonempty unique searched products",()=>{{pm.expect(j.products).not.to.be.empty;pm.expect(new Set(j.products.map(p=>p.id)).size).eq(j.products.length);j.products.forEach(p=>{{pm.expect(Number.isInteger(p.id)&&p.id>0).to.be.true;pm.expect(p.name).to.be.a("string").that.is.not.empty;pm.expect(p.price).to.be.a("string").that.is.not.empty;pm.expect(p.brand).to.be.a("string").that.is.not.empty;pm.expect(p.category).to.be.an("object");}});}});const literalMatches=j.products.filter(p=>typeof p.name==="string"&&p.name.toLowerCase().includes("{term}")).length;console.log(JSON.stringify({{criterion:"exploratory_literal_name",search_term:"{term}",total:j.products.length,literal_name_matches:literalMatches,literal_name_nonmatches:j.products.length-literalMatches}}));'))
public.extend([
 item("API-008 Missing search parameter","POST","/api/searchProduct",[400],data={},assertions=message_contains("search_product")),
 item("API-009 Nonexistent product","POST","/api/searchProduct",[200],data={"search_product":"qa_nonexistent_7f1e2c"},assertions='pm.test("Empty products",()=>pm.expect(j.products).to.eql([]));'),
 item("API-010 Empty search exploratory","POST","/api/searchProduct",[200,400],data={"search_product":""},assertions='pm.test("Structured result",()=>{if(Number(j.responseCode)===200)pm.expect(j.products).to.be.an("array");else pm.expect(j.message).to.be.a("string");});'),
 item("API-011 Missing login email","POST","/api/verifyLogin",[400],data={"password":"synthetic"},assertions=message_contains("missing")),
 item("API-012 Missing login password","POST","/api/verifyLogin",[400],data={"email":"{{unknown_email}}"},assertions=message_contains("missing")),
 item("API-013 Missing login fields","POST","/api/verifyLogin",[400],data={},assertions=message_contains("missing")),
 item("API-014 Unknown synthetic user","POST","/api/verifyLogin",[404],data={"email":"{{unknown_email}}","password":"synthetic"},assertions=message_contains("not found")),
 item("API-015 Unsupported login DELETE","DELETE","/api/verifyLogin",[405],assertions=message_contains("not supported")),
 item("API-016 Empty login email exploratory","POST","/api/verifyLogin",[400,404],data={"email":"","password":"synthetic"}),
 item("API-017 Empty login password exploratory","POST","/api/verifyLogin",[400,404],data={"email":"{{unknown_email}}","password":""}),
 item("API-018 Unknown user detail exploratory","GET","/api/getUserDetailByEmail",[400,404],params={"email":"{{unknown_email}}"},assertions='pm.test("No user details",()=>pm.expect(Boolean(j.user)).to.be.false);'),
])
credentials={"email":"{{fixture_email}}","password":"{{fixture_password}}"}
account={**credentials,"name":"QA Fixture","title":"Mr","birth_date":"10","birth_month":"January","birth_year":"1995","firstname":"QA","lastname":"Fixture","company":"Synthetic","address1":"Practice Street 1","address2":"","country":"Canada","zipcode":"A1A1A1","state":"Test State","city":"Test City","mobile_number":"0000000000"}
own=[
 item("API-019 Create own fixture","POST","/api/createAccount",[201],data=account,own=True,create=True,assertions=message_contains("created")),
 item("API-020 Valid owned login","POST","/api/verifyLogin",[200],data=credentials,own=True,assertions=message_contains("exists")),
 item("API-021 Invalid password (own fixture)","POST","/api/verifyLogin",[404],data={**credentials,"password":"incorrect-synthetic"},own=True,assertions=message_contains("not found")),
 item("API-022 Own account detail","GET","/api/getUserDetailByEmail",[200],params={"email":"{{fixture_email}}"},own=True,assertions='pm.test("Own identity",()=>pm.expect(Boolean(j.user && j.user.email===pm.variables.get("fixture_email"))).to.be.true);'),
 item("API-023 Duplicate owned registration","POST","/api/createAccount",[400,409],data=account,own=True),
 item("API-024a Update own fixture","PUT","/api/updateAccount",[200],data={**account,"name":"QA Fixture Updated","city":"Test City Updated"},own=True),
 item("API-024b Read updated fixture","GET","/api/getUserDetailByEmail",[200],params={"email":"{{fixture_email}}"},own=True,assertions='pm.test("Updated fields",()=>{pm.expect(j.user.name).eq("QA Fixture Updated");pm.expect(j.user.city).eq("Test City Updated");});'),
 item("API-025a Delete own fixture","DELETE","/api/deleteAccount",[200],data=credentials,own=True,assertions=message_contains("deleted")),
 item("API-025b Verify own fixture deleted","POST","/api/verifyLogin",[404],data=credentials,own=True,assertions=message_contains("not found")),
 item("API-025c Verify own detail absent","GET","/api/getUserDetailByEmail",[404],params={"email":"{{fixture_email}}"},own=True,assertions='pm.test("Own detail absent",()=>pm.expect(Boolean(j.user)).to.be.false);'),
]
collection={
 "info":{"name":"Automation Exercise | QA API Portfolio","schema":"https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
 "description":"Pruebas seriales. Carpeta pública sin alta; carpeta de cuenta propia opt-in, ejecutar en orden con demora 2000 ms. No usar credenciales reales."},
 "variable":[{"key":"base_url","value":"https://automationexercise.com"},{"key":"allow_write","value":"false"},{"key":"private_recovery_ready","value":"false"},{"key":"global_stateful_clearance","value":"false"}],
 "event":[event("prerequest",'''
if(pm.variables.get("base_url") !== "https://automationexercise.com" || pm.variables.get("qa_halt") === "true") pm.execution.skipRequest();
'''), event("test",'''
let valid=false; let business=0;
try {
  const j=pm.response.json();
  business=Number(j.responseCode);
  valid=Boolean(j && /^[0-9]{3}$/.test(String(j.responseCode)) && business>=100 && business<=599);
} catch (_) {}
if (!valid || [401,403,429].includes(pm.response.code) || pm.response.code>=500 || [401,403,429].includes(business) || business>=500) {
  pm.variables.set("qa_halt","true");
  pm.execution.setNextRequest(null);
}
''')],
 "item":[{"name":"01 - Public contracts (18 cases)","item":public},
 {"name":"02 - Synthetic owned account (7 cases, 10 requests)","item":own}]
}
(BASE/"postman"/"automation-exercise.postman_collection.json").write_text(json.dumps(collection,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
