const $=s=>document.querySelector(s), esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const validUrl=s=>{try{const u=new URL(s,location.href);return ["https:","http:"].includes(u.protocol)?u.href:""}catch{return""}};
function toast(t){const n=$("#toast");n.textContent=t;n.classList.add("show");setTimeout(()=>n.classList.remove("show"),2200)}
function platform(p=""){p=p.toLowerCase();return p.includes("facebook")?["facebook","f"]:p.includes("tiktok")?["tiktok","♪"]:["youtube","▶"]}
function formatDate(value){const m=String(value||"").match(/^(\d{4})-(\d{2})-(\d{2})/);return m?m[3]+"/"+m[2]+"/"+m[1]:String(value||"")}
function article(a,featured=false){
 const u=validUrl(a.url);if(!u)return"";
 const im=validUrl(a.image);
 const title=esc(a.title||"Bài viết Báo Thanh Hóa");
 const meta=esc(a.source||"Báo Thanh Hóa")+(a.date?" · "+esc(formatDate(a.date)):"");
 if(featured){
  const image=im?'<img class="article-thumb" src="'+im+'" alt="" loading="lazy">':'<span class="article-thumb article-thumb-empty" aria-hidden="true"></span>';
  return '<a class="featured-article" href="'+u+'" target="_blank" rel="noopener noreferrer">'+image+'<span class="featured-copy"><span class="article-kicker">MỚI NHẤT</span><span class="article-title">'+title+'</span><span class="article-meta">'+meta+'</span></span></a>';
 }
 return '<a class="article-card" href="'+u+'" target="_blank" rel="noopener noreferrer"><span class="article-copy"><span class="article-title">'+title+'</span><span class="article-meta">'+meta+'</span></span><span class="article-arrow" aria-hidden="true">›</span></a>';
}
function renderArticles(items){
 const a=items.filter(x=>x.visible!==false&&validUrl(x.url)).sort((x,y)=>Number(y.pinned===true)-Number(x.pinned===true)||(x.order??100)-(y.order??100)||((Date.parse(y.date||"")||0)-(Date.parse(x.date||"")||0)));
 $("#articleCount").textContent=a.length;
 $("#articlesList").innerHTML=a.length?article(a[0],true)+'<div class="article-list">'+a.slice(1,6).map(x=>article(x)).join("")+(a.length>6?'<a class="articles-more" href="bai-viet.html">XEM THÊM BÀI VIẾT <span aria-hidden="true">→</span></a>':"")+'</div>':'<p class="empty-state">Nội dung bài báo sẽ được cập nhật tại đây.</p>';
 $("#articlesList").querySelectorAll("img.article-thumb").forEach(img=>img.addEventListener("error",()=>{const fallback=document.createElement("span");fallback.className="article-thumb article-thumb-empty";fallback.setAttribute("role","img");fallback.setAttribute("aria-label","Ảnh đại diện đang cập nhật");img.replaceWith(fallback)},{once:true}));
}
function renderSocial(items,limit=6){
 const a=items.filter(x=>x.visible!==false&&validUrl(x.url)).sort((x,y)=>Number(y.pinned===true)-Number(x.pinned===true)||(x.order??999)-(y.order??999));
 $("#socialCount").textContent=a.length;
 $("#socialList").innerHTML=a.slice(0,limit).map(x=>{
  const [c,g]=platform(x.platform||x.type);
  const label=x.typeLabel||x.type||"Video";
  return '<a class="social-item" href="'+validUrl(x.url)+'" target="_blank" rel="noopener noreferrer"><span class="social-icon '+c+'" aria-hidden="true">'+g+'</span><span class="social-copy"><span class="social-title">'+esc(x.title||"Video")+'</span><span class="social-platform">'+esc(label)+'</span></span><span class="play-button" aria-hidden="true">▶</span></a>';
 }).join("")||'<p class="empty-state">Chưa có video. Hãy thêm video trong CMS → Mạng xã hội.</p>';
 const more=$("#viewAllSocial");
 more.hidden=a.length===0;
 more.textContent="XEM THÊM VIDEO →";
 more.onclick=()=>{location.href="mang-xa-hoi.html"};
}
async function init(){const [c,a,s]=await Promise.all(["data/site.json","data/articles.json","data/social.json"].map(x=>fetch(x,{cache:"no-store"}).then(r=>{if(!r.ok)throw Error(x);return r.json()})));document.title=c.seo?.title||document.title;const d=$('meta[name="description"]');if(d&&c.seo?.description)d.content=c.seo.description;const ogTitle=$('meta[property="og:title"]'),ogDesc=$('meta[property="og:description"]'),ogImage=$('meta[property="og:image"]');if(ogTitle&&c.seo?.title)ogTitle.content=c.seo.title;if(ogDesc&&c.seo?.description)ogDesc.content=c.seo.description;if(ogImage&&c.seo?.ogImage)ogImage.content=new URL(c.seo.ogImage,location.href).href;const canonical=$("#canonicalLink");if(canonical&&c.seo?.canonicalUrl)canonical.href=c.seo.canonicalUrl;const ogUrl=$('meta[property="og:url"]');if(ogUrl&&c.seo?.canonicalUrl)ogUrl.content=c.seo.canonicalUrl;const twImage=$('meta[name="twitter:image"]');if(twImage&&c.seo?.ogImage)twImage.content=new URL(c.seo.ogImage,location.href).href;$("#sectionNav").hidden=c.header?.showNavigation!==true;document.querySelectorAll("[data-site-logo]").forEach(img=>{if(c.header?.logo)img.src=c.header.logo});const mobile=$("#heroMobileSource"),desktop=$("#heroDesktopImage");if(mobile&&c.hero?.mobileBanner)mobile.srcset=c.hero.mobileBanner;if(desktop&&c.hero?.desktopBanner)desktop.src=c.hero.desktopBanner;const hero=$("#hero");if(desktop){const markLoaded=()=>hero?.classList.add("has-banner");const markMissing=()=>hero?.classList.remove("has-banner");if(desktop.complete&&desktop.naturalWidth>0)markLoaded();desktop.addEventListener("load",markLoaded);desktop.addEventListener("error",markMissing)}$("#footerText").textContent=c.footer?.description||"";$("#footerCopyright").textContent=c.footer?.copyright||"";renderArticles(a);renderSocial(s,c.display?.socialInitialCount||8);$("#totalCount").textContent=Number($("#articleCount").textContent)+Number($("#socialCount").textContent)}
$("#shareButton").addEventListener("click",()=>{const m=$("#shareMenu");m.hidden=!m.hidden;$("#shareButton").setAttribute("aria-expanded",String(!m.hidden))});$("#shareFacebook").href="https://www.facebook.com/sharer/sharer.php?u="+encodeURIComponent(location.href);$("#shareZalo").addEventListener("click",()=>window.open("https://zalo.me/share?url="+encodeURIComponent(location.href),"_blank","noopener,noreferrer"));$("#copyLink").addEventListener("click",async()=>{try{await navigator.clipboard.writeText(location.href);toast("Đã sao chép liên kết")}catch{toast("Không thể sao chép liên kết trên trình duyệt này")}$("#shareMenu").hidden=true});document.addEventListener("click",e=>{if(!e.target.closest(".share-wrap"))$("#shareMenu").hidden=true});init().catch(e=>{console.error(e);toast("Chưa tải được dữ liệu trang")});