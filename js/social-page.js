const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const validUrl=s=>{try{const u=new URL(s,location.href);return ["https:","http:"].includes(u.protocol)?u.href:""}catch{return""}};
function platform(p=""){p=p.toLowerCase();return p.includes("facebook")?["facebook","f"]:p.includes("tiktok")?["tiktok","♪"]:["youtube","▶"]}
async function initSocialPage(){
 const res=await fetch("data/social.json");if(!res.ok)throw Error("Không tải được dữ liệu video");
 const items=await res.json();
 const list=items.filter(x=>x.visible!==false&&validUrl(x.url)).sort((x,y)=>Number(y.pinned===true)-Number(x.pinned===true)||(x.order??999)-(y.order??999));
 document.title="Mạng xã hội ("+list.length+") | 80 năm Ngày Toàn quốc kháng chiến – Báo Thanh Hóa";
 document.querySelector("#socialArchiveList").innerHTML=list.map(x=>{
  const [c,g]=platform(x.platform||x.type);
  const label=x.typeLabel||x.type||"Video";
  return '<a class="social-item" href="'+validUrl(x.url)+'" target="_blank" rel="noopener noreferrer"><span class="social-icon '+c+'" aria-hidden="true">'+g+'</span><span class="social-copy"><span class="social-title">'+esc(x.title||"Video")+'</span><span class="social-platform">'+esc(label)+'</span></span><span class="play-button" aria-hidden="true">▶</span></a>';
 }).join("")||'<p class="empty-state">Chưa có video nào được hiển thị.</p>';
}
initSocialPage().catch(e=>{console.error(e);document.querySelector("#socialArchiveList").innerHTML='<p class="empty-state">Chưa tải được danh sách video. Vui lòng thử lại.</p>'});
