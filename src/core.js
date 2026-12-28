export const LIMITS={maxLines:80,maxText:18000,maxLine:300,maxValue:2000};
const clean=s=>s.trim().replace(/^(?:\d+[.)]\s*|[-•*]\s+)/,'');
const count=(t,u)=>u==='words'?t.trim().split(/\s+/).filter(Boolean).length:[...t].length;
const safeNumber=v=>{const n=Number(v);return Number.isSafeInteger(n)&&n>=0&&n<=100000?n:null};
export function parseRequirements(raw){
 if(typeof raw!=='string'||!raw.trim()) throw new Error('Paste at least one requirement.');
 if(raw.length>LIMITS.maxText)throw new Error('Keep the source below 18,000 characters.');
 const lines=raw.split(/\r?\n/).map(clean).filter(Boolean);
 if(lines.length>LIMITS.maxLines)throw new Error('Keep one checklist to 80 requirements.');
 if(lines.some(l=>l.length>LIMITS.maxLine))throw new Error('Keep each requirement under 300 characters.');
 return lines.map((line,i)=>{
 const negativeRequired=/\b(?:not\s+|non[-\s]+)(?:required|mandatory)\b/gi;
 const negativeOptional=/\b(?:not\s+|non[-\s]+)optional\b/gi;
 const withoutNegations=line.replace(negativeRequired,' ').replace(negativeOptional,' ');
 const optional=/\boptional\b/i.test(withoutNegations)||[...line.matchAll(negativeRequired)].length>0;
 const required=/\brequired\b|\*$|\bmandatory\b/i.test(withoutNegations)||[...line.matchAll(negativeOptional)].length>0;
 const rules=[];
 const re=/\b(max(?:imum)?|min(?:imum)?|at most|at least|up to)\s*[:=]?\s*(\d{1,6})\s*(characters?|chars?|words?)\b/gi;
 for(const match of line.matchAll(re)){ const n=safeNumber(match[2]);if(n!==null)rules.push({type:/^min|at least/i.test(match[1])?'min':'max',n,unit:/word/i.test(match[3])?'words':'characters'}); }
 const email=/\b(?:type:\s*email|valid email|email address)\b/i.test(line);
 const url=/\b(?:type:\s*url|https? url|valid url|portfolio url)\b/i.test(line);
 const manual=/\b(?:upload|attachment|document|certificate|consent|signature|transcript|scan|pdf|photo|eligibility)\b/i.test(line);
 // The textarea uses a UTF-16 length cap. A text draft cannot contain more Unicode code points
 // than that cap, or more than ceil(cap/2) whitespace-separated one-character words.
 const beyondEditor=rules.some(r=>r.type==='min'&&r.n>(r.unit==='words'?Math.ceil(LIMITS.maxValue/2):LIMITS.maxValue));
 return {id:i+1,label:line,required:!optional||required,explicitRequired:required,explicitOptional:optional,rules,type:manual||beyondEditor?'manual':email?'email':url?'url':'text',manualReason:beyondEditor?'Minimum length exceeds this app’s 2,000-character draft capacity. Check the answer in the original form and confirm manually.':''};
 });
}
export function contradictions(row){
 const result=[];
 if(row.explicitRequired&&row.explicitOptional)result.push('Marked both required and optional.');
 for(const u of ['words','characters']){const min=Math.max(0,...row.rules.filter(r=>r.type==='min'&&r.unit===u).map(r=>r.n));const max=Math.min(Infinity,...row.rules.filter(r=>r.type==='max'&&r.unit===u).map(r=>r.n));if(min>max)result.push('Minimum '+u+' exceeds maximum.');}
 return result;
}
export function inspect(row,state={}){ 
 const issues=contradictions(row);
 if(issues.length)return {kind:'conflict',issues};
 const value=typeof state.value==='string'?state.value.trim():'';
 if(state.status==='blocked')return {kind:'blocked',issues:['You marked this as blocked.']};
 if(state.status==='skip')return row.required?{kind:'missing',issues:['Required items cannot be skipped.']}:{kind:'skipped',issues:[]};
 if(row.type==='manual'){if(state.status==='done')return {kind:'ready',issues:[]};return {kind:'review',issues:[row.manualReason||'Confirm this item manually.']}}
 if(!value) return {kind:row.required?'missing':'optional',issues:[row.required?'Add a draft value.':'Optional; leave blank if not relevant.']};
 if(row.type==='email'&&!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value))issues.push('Enter a plausible email address.');
 if(row.type==='url'){try{const parsed=new URL(value);if(!['http:','https:'].includes(parsed.protocol)||!parsed.hostname.includes('.')||parsed.username||parsed.password)throw Error()}catch{issues.push('Enter a public http(s) URL without credentials.');}}
 for(const rule of row.rules){const c=count(value,rule.unit);if((rule.type==='min'&&c<rule.n)||(rule.type==='max'&&c>rule.n))issues.push((rule.type==='min'?'At least ':'At most ')+rule.n+' '+rule.unit+' (currently '+c+').');}
 return {kind:issues.length?'invalid':'ready',issues};
}
export function summarize(rows,states){const counts={ready:0,conflict:0,blocked:0,missing:0,review:0,invalid:0,optional:0,skipped:0};for(const row of rows)counts[inspect(row,states[row.id]).kind]++;const total=rows.length;const finished=counts.ready+counts.skipped;return {counts,total,finished,needsAction:counts.conflict+counts.blocked+counts.missing+counts.review+counts.invalid,percent:total?Math.round(finished/total*100):0}}
export function report(rows,states,includeLabels=false){
 const overview=summarize(rows,states);
 const lines=['FormReady · preflight checklist','Local validation only; not a submission or eligibility decision.','',overview.finished+'/'+overview.total+' completed · '+overview.needsAction+' need action',''];
 for(const row of rows){const result=inspect(row,states[row.id]);lines.push('#'+row.id+' · '+(includeLabels?row.label+' · ':'')+result.kind.toUpperCase());for(const issue of result.issues)lines.push('  - '+issue);}
 lines.push('','Draft values omitted. Manual confirmations are self-reported.');
 return lines.join('\n');
}
export const demoSource='1. Applicant name (required)\n2. University email address (required)\n3. Portfolio URL (required)\n4. Motivation statement (required, min 12 words, max 280 characters)\n5. Upload proof of enrollment (required)\n6. Confirm program eligibility (required)\n7. Additional notes (optional)';
export const demoStates={1:{value:'Alex Morgan'},2:{value:'alex@example.edu'},3:{value:'https://example.org/portfolio'},4:{value:'I enjoy building small tools for my campus.'},5:{status:'done'},6:{status:'pending'},7:{status:'skip'}};
