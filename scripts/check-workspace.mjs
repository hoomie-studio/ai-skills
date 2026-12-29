#!/usr/bin/env node
// Workspace static regression checks. For actual behavior also run the browser cases in docs/agent-autonomy.md.
import { readFileSync } from 'node:fs';
function validateWorkspace(html,mapHTML,foodJSON,beforeHTML=null,allowedChanges=[]){
  const errors=[];
  const must=(ok,why)=>{if(!ok)errors.push(why)};
  const sectionsOf=s=>[...s.matchAll(/<section\b[^>]*\bid="([^"]+)"[^>]*\bclass="[^"]*\brule\b[^"]*"[^>]*>([\s\S]*?)<\/section>/g)].map(m=>({id:m[1],body:m[2]}));
  const sections=sectionsOf(html),byId=new Map(sections.map(s=>[s.id,s.body])); 
  must(sections.length===byId.size,"Duplicate section IDs.");
  const nav=[...html.matchAll(/<a\b[^>]*\bhref="#([^"]+)"[^>]*\bdata-section="([^"]+)"[^>]*>/g)];
  for(const m of nav)must(m[1]===m[2]&&byId.has(m[1]),"Broken sidebar route: "+m[1]);
  for(const id of byId.keys())must(nav.some(m=>m[1]===id),"Section without sidebar entry: "+id);
  must(html.includes('some(section=>section.id===hash)')&&!html.includes('1[0-3]'),"Routing must resolve existing sections, not a fixed numeric whitelist.");
  for(const id of ["reading-smaller","reading-larger","reading-theme","reading-font","reading-reset","reading-size"])must(html.includes('id="'+id+'"'),"Reading control missing: "+id);
  must(html.includes("mira-reading-preferences-v1"),"Reading preference persistence missing.");
  must(html.includes('max-width:100%;margin-inline:0'),"Full-width article alignment missing.");
  must((html.match(/class="nav-scenario"/g)||[]).length===9,"All nine shared rules need scenario tags.");
  const illustrated=["rule-15","rule-16","rule-17","rule-18","rule-20","rule-21","rule-24","rule-25","rule-26","rule-27","rule-28"];
  for(const id of illustrated){const body=byId.get(id)||"";must(/^<h1>[^<]+<\/h1><p class="source">[\s\S]*?<\/p><(?:figure|div) class="study-hero/.test(body),"Title, source, and illustration order changed: "+id);must(!/<figure class="study-hero">\s*<a\b/.test(body),"Cover must not open image popup: "+id);}
  must(!html.includes("photo-window-bar"),"Decorative window toolbar remains.");
  must(html.includes("width:100%;max-width:880px;margin:0 0 1.15em"),"Plain left-aligned images missing.");
  let collection=byId.get("rule-12")||"";
  for(const id of ["rule-25","rule-26"])must(collection.includes("href=\"#"+id+"\"")&&html.includes("research-tag\">#研究"),"Research note link/tag missing: "+id);
  for(const source of ["https://www.threads.com/@vinoisme/post/DhiCwVKmekq","https://www.instagram.com/reel/Dgkb3izBPHk/","https://doi.org/10.3390/rs12152447"])must(collection.includes(source),"Research reference missing: "+source);
  let offshore=byId.get("rule-5")||"";
  must((offshore.match(/<tbody>[\s\S]*?<\/tbody>/)?.[0].match(/<tr>/g)||[]).length===6,"Offshore project table missing or row count changed.");
  for(const asset of ["case-offshore-monthly.png","case-offshore-spatial.png"])must(offshore.includes('src="assets/'+asset+'"'),"Offshore image missing: "+asset);
  must(offshore.includes("本次學到的通用規則"),"Offshore project summary missing.");
  const poster=byId.get("rule-14")||"";
  must((poster.match(/<img\s[^>]*src="data:image\/jpeg;base64,/g)||[]).length===7,"Poster note must contain seven screenshot references.");
  must(/food-map\.html\?v=\d+/.test(html),"Food map embed lacks a version.");
  must(mapHTML.includes("mira-food-visited-v1"),"Visited-state persistence key changed.");
  must(mapHTML.includes('["light","淺色"]')&&mapHTML.includes('["dark","深色"]'),"Light/dark basemap selector missing.");
  let food;
  try{food=JSON.parse(foodJSON);must(Array.isArray(food)&&food.length>0,"Food list empty or malformed.");if(Array.isArray(food)){must(new Set(food.map(x=>x.id)).size===food.length&&food.every(x=>x.id),"Food IDs missing or duplicated.");for(const x of food)if(x.lat!=null||x.lon!=null)must(Number.isFinite(x.lat)&&Math.abs(x.lat)<=90&&Number.isFinite(x.lon)&&Math.abs(x.lon)<=180,"Invalid coordinates: "+x.id)}}catch{errors.push("Food list invalid JSON.")}
  for(const s of sections){
    if(!['rule-2','rule-19'].includes(s.id))must(!/<(?:figcaption|p|small)\b[^>]*>\s*(?:本次由\s*)?AI\s*生成示意(?:[。：「]|\s*<)/i.test(s.body),"Unnecessary image production caption: "+s.id);
  }
  if(beforeHTML){const old=sectionsOf(beforeHTML);for(const s of old)if(!allowedChanges.includes(s.id))must(byId.has(s.id)&&byId.get(s.id)===s.body,"Unapproved section changed: "+s.id)}
  return errors;
}
const read=p=>readFileSync(p,'utf8');
const args=process.argv.slice(2);const before=args.includes('--before')?read(args[args.indexOf('--before')+1]):null;
const allowed=args.includes('--allow')?args[args.indexOf('--allow')+1].split(','):[];
const errors=validateWorkspace(read('docs/index.html'),read('docs/food-map.html'),read('docs/food-places.json'),before,allowed);
if(errors.length){console.error(errors.join('\n'));process.exitCode=1}else console.log('Workspace static checks passed. Browser acceptance tests still required.');
