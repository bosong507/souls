// Service Worker - 支持离线访问和缓存
const CACHE_NAME = 'immersive-system-v1';
const urlsToCache = [
  '/',
  '/static/css/styles.css',
  '/static/js/scene.js',
  '/static/js/city-scene.js',
  '/static/js/nature-scene.js',
  '/static/js/space-scene.js',
  '/static/img/logo.jpg',
  '/static/img/banner.jpg'
];

// 安装事件 - 缓存资源
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('缓存已打开');
        return cache.addAll(urlsToCache);
      })
  );
});

// 激活事件 - 清理旧缓存
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames.map((cacheName) => {
          if (cacheName !== CACHE_NAME) {
            console.log('删除旧缓存:', cacheName);
            return caches.delete(cacheName);
          }
        })
      );
    })
  );
});

// 拦截请求 - 使用缓存
self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request)
      .then((response) => {
        // 如果缓存中有，返回缓存；否则从网络获取
        return response || fetch(event.request);
      })
  );
});