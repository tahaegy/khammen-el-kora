/* خمّن اللاعب - service worker
   كل ما رقم النسخة هنا يتغيّر، الكاش القديم بيتشال بالكامل والملفات تتحمّل من جديد. */
var CACHE = "khammen-el-laeb-v4";
var ASSETS = ["./", "index.html", "manifest.json", "manifest-en.json", "icon-192.png", "icon-512.png"];

self.addEventListener("install", function(e){
  e.waitUntil(
    caches.open(CACHE)
      .then(function(c){ return c.addAll(ASSETS); })
      .then(function(){ return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function(e){
  e.waitUntil(
    caches.keys()
      .then(function(keys){
        return Promise.all(keys.map(function(k){ return k === CACHE ? null : caches.delete(k); }));
      })
      .then(function(){ return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function(e){
  var req = e.request;
  if (req.method !== "GET") return;
  var url;
  try { url = new URL(req.url); } catch(err){ return; }
  if (url.origin !== self.location.origin) return;

  /* رقم النسخة: من الشبكة دايماً، عمره ما يتخزن ولا يتقرا من كاش */
  if (url.pathname.slice(-10) === "build.json") {
    e.respondWith(
      fetch(req, {cache: "no-store"}).catch(function(){
        return new Response("{}", {headers: {"Content-Type": "application/json"}});
      })
    );
    return;
  }

  /* الصفحة نفسها: من الشبكة على طول مع تخطي كاش المتصفح، والنسخة المخزنة للاوفلاين بس */
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req, {cache: "no-store"})
        .then(function(res){
          if (res && res.status === 200 && res.type === "basic") {
            var copy = res.clone();
            caches.open(CACHE).then(function(c){ c.put(req, copy); });
          }
          return res;
        })
        .catch(function(){
          return caches.match(req, {ignoreSearch: true})
            .then(function(hit){ return hit || caches.match("index.html"); });
        })
    );
    return;
  }

  /* الباقي: الكاش الأول، وبعده الشبكة */
  e.respondWith(
    caches.match(req, {ignoreSearch: true}).then(function(hit){
      if (hit) return hit;
      return fetch(req).then(function(res){
        if (res && res.status === 200 && res.type === "basic") {
          var copy = res.clone();
          caches.open(CACHE).then(function(c){ c.put(req, copy); });
        }
        return res;
      });
    })
  );
});
