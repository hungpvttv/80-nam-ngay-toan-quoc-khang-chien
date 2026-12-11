const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const validUrl=s=>{try{const u=new URL(s,location.href);return ["https:","http:"].includes(u.protocol)?u.href:""}catch{return""}};
function formatDate(v){const m=String(v||"").match(/^(\d{4})-(\d{2})-(\d{2})/);return m?m[3]+"/"+m[2]+"/"+m[1]:String(v||"")}
async function initArchive(){
 const res=await fetch("data/articles.json");if(!res.ok)throw Error("Không tải được dữ liệu bài viết");
 const items=await res.json();
 const list=items.filter(x=>x.visible!==false&&validUrl(x.url)).sort((x,y)=>Number(y.pinned===true)-Number(x.pinned===true)||(x.order??100)-(y.order??100)||((Date.parse(y.date||"")||0)-(Date.parse(x.date||"")||0)));
 document.title="Tất cả bài viết ("+list.length+") | 80 năm Ngày Toàn quốc kháng chiến – Báo Thanh Hóa";
 document.querySelector("#archiveList").innerHTML=list.map(x=>'<a class="archive-item" href="'+validUrl(x.url)+'" target="_blank" rel="noopener noreferrer"><span><span class="archive-item-title">'+esc(x.title||"Bài viết Báo Thanh Hóa")+'</span><span class="archive-item-meta">'+esc(x.source||"Báo Thanh Hóa")+(x.date?" · "+esc(formatDate(x.date)):"")+'</span></span><span class="archive-item-arrow" aria-hidden="true">›</span></a>').join("")||'<p class="empty-state">Chưa có bài viết nào được hiển thị.</p>';
}
initArchive().catch(e=>{console.error(e);document.querySelector("#archiveList").innerHTML='<p class="empty-state">Chưa tải được danh sách bài viết. Vui lòng thử lại.</p>'});
