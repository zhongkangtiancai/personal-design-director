// Node >=22.18. No network unless the user authorizes frames for a listed preview.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {spawnSync} from 'node:child_process';
const [runtime,mode,...args]=process.argv.slice(2);
if(!runtime||!mode)throw Error('Expected OpenMotion path, stats | find QUERY [collection] [ratio] | board QUERY NEW.jpg [collection] [ratio] | frames ID NEW.jpg [seconds] [fps]');
const root=path.resolve(runtime);
const {libraryTemplates:items}=await import(pathToFileURL(path.join(root,'template-catalog.ts')).href);
const valid=u=>/^https:\/\/static\.heygen\.ai\/(?:hyperframes-oss|hyperframes)\/[a-zA-Z0-9._/-]+\.mp4(\?v=\d+)?$/.test(u||'');
function cover(t){
 if(!/^\/web\/catalog\/(covers|template-frames)\/[a-f0-9]+\.(webp|jpg)$/.test(t.posterUrl||''))return;
 const p=path.join(root,t.posterUrl);
 if(fs.existsSync(p) && fs.statSync(p).isFile() && fs.realpathSync(p)===p)return p;
}
const alias={'剪辑':'cut edit montage','弧线':'curve arc circular','轮廓':'shape silhouette match','匹配':'match cut','实景':'footage landscape camera','人文':'life people story','城市':'city urban skyline','遮挡':'occlusion reveal wipe','稳定':'steady static','速度':'pace speed','取景':'framing composition','实物':'object macro texture','品牌识别':'identity logo','层级':'hierarchy focus','网格':'grid layout','讲解':'explain tutorial','对照':'comparison compare','动线':'path transition','阅读':'title hierarchy legibility','片头':'hook opening intro','开场':'hook opening','结尾':'cta outro','转场':'turn transition wipe','演示':'proof demo','产品':'product app ui','品牌':'brand logo','数据':'chart graph counter data','图表':'chart graph','科技':'tech software ai','摄影':'camera footage','推进':'camera_push zoom','拉焦':'focus_pull','光影':'light glow flare','排版':'kinetic_type typography text','文字':'type text title','口播':'a-roll presenter','人物':'character portrait people','音乐':'music audio','节奏':'beat rhythmic','发布':'launch reveal','奢华':'luxury premium elegant','极简':'minimal clean','手机':'phone mobile','界面':'ui screen','动画':'animation','图标':'icon','滚动':'scroll','教育':'education explain','地图':'map globe','金融':'finance stock','电商':'sale shop price','片尾':'cta outro'};
if(mode==='stats'){
 console.log({total:items.length,previews:items.filter(t=>valid(t.previewUrl)).length,localPosters:items.filter(cover).length,collections:Object.fromEntries(Object.entries(Object.groupBy(items,t=>t.collection)).map(([k,v])=>[k,v.length]))});
 }else if(mode==='find'||mode==='board'){
 const [query='',...rest]=args;
 const target=mode==='board'?rest.shift():undefined;
 const [group='all',ratio='all']=rest;
 const q=query.toLowerCase();
 const terms=[...new Set([...q.matchAll(/[a-z0-9_@-]+|[\u4e00-\u9fff]+/g)].map(m=>m[0]).concat(Object.entries(alias).filter(([k])=>q.includes(k)).flatMap(([,v])=>v.split(' '))))];
 const hits=[];
 for(const t of items){
  if(group!=='all'&&group!==t.collection||ratio!=='all'&&ratio!==t.ratio)continue;
  const vec=[t.role,...t.tags,t.title,t.description,t.author,t.id].filter(Boolean).join(' ').toLowerCase().split(/[^a-z0-9_@一-龥-]+/);
  const match=terms.filter(w=>vec.some(x=>x===w||x.split(/[_-]/).includes(w)));
  if(!match.length)continue;
  const score=match.reduce((n,w)=>n+(t.id.toLowerCase()===w?100:t.role===w||t.tags.includes(w)?5:2),0)+(valid(t.previewUrl)?1:0);
  hits.push({score,match,id:t.id,title:t.title,collection:t.collection,role:t.role,seconds:t.duration,ratio:t.ratio,author:t.author,source:t.sourceUrl,preview:valid(t.previewUrl)?t.previewUrl:undefined,localPoster:cover(t)});
 }
 hits.sort((a,b)=>b.score-a.score);
 if(mode==='find'){
  console.log(JSON.stringify(hits.slice(0,8),null,2));
 }else{
  const picks=hits.filter(t=>t.localPoster).slice(0,6);
  if(!picks.length)throw Error('No matching local covers. Try another query or use an authorized reference.');
  if(!target?.endsWith('.jpg')||fs.existsSync(target))throw Error('Choose a new local .jpg file');
  const dest=path.resolve(target);
  if(dest.startsWith('\\\\')||!fs.existsSync(path.dirname(dest)))throw Error('Use an existing local directory');
  const flags=['-nostdin','-n','-v','error','-filter_complex_threads','1'];
  const filters=[];
  for(const [i,t] of picks.entries()){
   flags.push('-threads','1','-protocol_whitelist','file,pipe','-i',t.localPoster);
   filters.push('['+i+':v]scale=380:236:force_original_aspect_ratio=decrease,pad=384:240:(ow-iw)/2:(oh-ih)/2:color=0x17191c,setsar=1,format=yuv420p[v'+i+']');
  }
  const order=picks.map((_,i)=>'[v'+i+']').join('');
  const layout=picks.map((_,i)=>(i%3*384)+'_'+(Math.floor(i/3)*240)).join('|');
  const final=picks.length===1?'[v0]null':order+'xstack=inputs='+picks.length+':layout='+layout+':fill=0x17191c';
  filters.push(final+'[page]');
  const proc=spawnSync('ffmpeg',[...flags,'-filter_complex',filters.join(';'),'-map','[page]',
     '-frames:v','1','-q:v','2','-f','image2pipe','-vcodec','mjpeg','pipe:1'],
     {timeout:30000,maxBuffer:4000000,windowsHide:true});
  if(proc.status!==0||!proc.stdout?.length)throw Error('Could not decode the local posters. Check FFmpeg and the catalog.');
  fs.writeFileSync(dest,proc.stdout,{flag:'wx'});
  console.log(JSON.stringify({scope:'local covers only, no playback or audio',cells:picks.map((t,i)=>({
   row:Math.floor(i/3)+1,column:i%3+1,id:t.id,title:t.title,source:t.source
  }))},null,2));
 }
}else if(mode==='frames'){
 const [id,out,start='0',fps='2']=args;
 const t=items.find(v=>v.id===id);
 if(!valid(t?.previewUrl)||!out?.endsWith('.jpg')||fs.existsSync(out)||!(Number(start)>=0&&Number(start)<3600)||![1,2,4,8,12].includes(Number(fps)))throw Error('Use listed ID with preview, new jpg, start in seconds, fps 1/2/4/8/12');
 const rate=Number(fps),from=Number(start);
 const proc=spawnSync('ffmpeg',['-nostdin','-n','-v','error','-rw_timeout','15000000','-protocol_whitelist','https,tls,tcp','-ss',String(from),'-i',t.previewUrl,'-t',String(12/rate),'-an','-vf','trim=duration='+12/rate+',fps='+rate+',scale=256:164:force_original_aspect_ratio=decrease,pad=256:164:(ow-iw)/2:(oh-ih)/2,tile=4x3','-frames:v','1','-q:v','2',out],{timeout:60000,encoding:'utf8'});
 if(proc.status!==0||!fs.existsSync(out)||!fs.statSync(out).size)throw Error(proc.stderr||'Preview unavailable or interval out of range');
 console.log({id,start:from,step:1/rate,untilAtMost:from+12/rate,source:t.previewUrl,scope:'sampled frames only, no audio; trailing empty cells may be padding'});
}else throw Error('Unknown action');
