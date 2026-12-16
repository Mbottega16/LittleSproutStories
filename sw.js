/* LittleSprout service worker.
   Strategy:
     - shell (all top-level pages, manifest, icons) precached on install
     - game pages, their backgrounds and their character sprites precached on install
     - everything else (books, sprites) cached the first time it is opened,
       so a book a child has read once will still open with no connection.
   Bump CACHE_VERSION whenever site files change, so old copies are cleared. */

const CACHE_VERSION = 'littlesprout-v57';

const SHELL = [
  './',
  './index.html',
  './brand.css',
  './characters.html',
  './privacy.html',
  './grants.html',
  './resources.html',
  './stats.html',
  './rewards.html',
  './shop.html',
  './book-nook.html',
  './book-nook-bookplate.html',
  './reading-passport.html',
  './board.html',
  './manifest.json',
  './assets/logo-sprout.webp',
  './assets/icons/icon-192.png',
  './assets/icons/icon-512.png'
];

// Games pick characters and poses at random, so a game can ask for any sprite
// in these sets on its first draw. Cache them all at install so the games open
// offline before the child has ever seen a given pose.
const GAME_PAGES = [
  './games/games.css',
  './games/feelings_faces.html',
  './games/pose_parade.html',
  './games/rhyme_time.html',
  './games/sentence_builder.html',
  './games/sound_it_out.html',
  './games/whos_missing.html',
  './games/word_dash.html',
  './games/helper_detective.html',
  './games/garden_harvest.html',
  './games/block_balance.html',
  './games/bug_safari.html',
  './games/river_hop.html'
];

const GAME_BACKGROUNDS = [
  './assets/site-bg.webp',
  './assets/backgrounds/garden_5.jpg',
  './assets/backgrounds/library_1.jpg',
  './assets/games/garden_spoiled.webp',
  './assets/games/garden_sunflower.webp',
  './assets/games/garden_tomato.webp',
  './assets/ui/button-sun.webp',
  './assets/ui/button-leaf.webp',
  './assets/ui/tile.webp',
  './assets/ui/choice.webp',
  './assets/ui/wash-yes.webp',
  './assets/ui/wash-no.webp',
  './assets/ui/curtain.webp',
  './assets/ui/river-bg.webp',
  './assets/ui/lilypad.webp',
  './assets/ui/log.webp',
  './assets/ui/soil-bg.webp',
  './assets/ui/hole.webp',
  './assets/ui/dirt.webp',
  './assets/ui/ladybug.webp',
  './assets/ui/butterfly.webp',
  './assets/ui/caterpillar.webp',
  './assets/ui/block-grain.webp'
];

// Art that single games load beyond the pose sets below. scripts/check_game_cache.py
// reads every game and fails if a picture a game can show is missing from this cache.
const GAME_ART = [
  './assets/sprites/marcus_happy_reaching.png',   // Block Balance
  './assets/sprites/maya_happy_walking.png',      // Garden Harvest
  './assets/sprites/maya_surprised_running.png'   // Garden Harvest
];

// Helper Detective shows the background of each helper's place (games/helper_detective.html HELPERS).
const HELPER_PLACES = ['firestation', 'police', 'library', 'doctor', 'school', 'barbershop',
  'bakery', 'garden', 'postoffice', 'repair', 'center'];

const SPRITE_CHARACTERS = ['maya', 'marcus', 'sophie', 'james'];
const SPRITE_MOODS = ['happy', 'sad', 'surprised', 'frustrated', 'neutral'];
const HAPPY_POSES = ['standing', 'waving', 'hands', 'looking', 'jumping', 'pointing', 'kneeling', 'running', 'sitting', 'giving', 'reaching', 'walking'];
const OTHER_POSES = ['standing', 'waving', 'hands', 'looking', 'sitting', 'kneeling'];

function gameSpriteUrls() {
  var urls = [];
  SPRITE_CHARACTERS.forEach(function (id) {
    SPRITE_MOODS.forEach(function (mood) {
      var poses = mood === 'happy' ? HAPPY_POSES : OTHER_POSES;
      poses.forEach(function (pose) {
        urls.push('./assets/sprites/' + id + '_' + mood + '_' + pose + '.png');
      });
    });
  });
  return urls;
}

const PRECACHE = Array.from(new Set(SHELL.concat(
  GAME_PAGES,
  GAME_BACKGROUNDS,
  GAME_ART,
  HELPER_PLACES.map(function (place) { return './assets/backgrounds/' + place + '.jpg'; }),
  gameSpriteUrls()
)));

// Add each file on its own so one miss can't break install; returns the URLs that failed.
function precache(cache, urls) {
  return Promise.all(urls.map(function (url) {
    return cache.add(url).then(function () { return null; }, function () { return url; });
  })).then(function (failed) { return failed.filter(Boolean); });
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE_VERSION)
      .then(function (cache) { return precache(cache, PRECACHE); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k !== CACHE_VERSION) return caches.delete(k);
      }));
    }).then(function () {
      // A file that failed during install (a dropped connection) would otherwise stay
      // missing until the next CACHE_VERSION: try once more for anything not cached yet.
      return caches.open(CACHE_VERSION).then(function (cache) {
        return Promise.all(PRECACHE.map(function (url) {
          return cache.match(url).then(function (hit) { return hit ? null : url; });
        })).then(function (missing) { return precache(cache, missing.filter(Boolean)); });
      }).catch(function () {});
    }).then(function () { return self.clients.claim(); })
  );
});

function putInCache(req, res) {
  if (res && res.status === 200 && res.type === 'basic') {
    var copy = res.clone();
    caches.open(CACHE_VERSION).then(function (cache) { cache.put(req, copy); });
  }
  return res;
}

self.addEventListener('fetch', function (event) {
  var req = event.request;

  // only handle same-origin GETs; let fonts/CDNs go straight to network
  if (req.method !== 'GET') return;
  if (new URL(req.url).origin !== self.location.origin) return;

  // HTML pages (navigations): network-first. A page that's already cached
  // used to be served instantly and stale -- CACHE_VERSION bumping only
  // helps from the SECOND visit onward, since the first post-deploy load
  // still hit the old cache entry before the background refresh finished.
  // Network-first means anyone online always sees the current page; the
  // cache is only the fallback when there's no connection at all.
  if (req.mode === 'navigate' || (req.headers.get('accept') || '').indexOf('text/html') !== -1) {
    event.respondWith(
      // 'reload' bypasses the browser's own HTTP cache, not just the SW
      // cache above it -- fetch(req) alone can still return a
      // browser-cached response for a page with no explicit Cache-Control
      // header (GitHub Pages doesn't set one), which would silently
      // defeat network-first the same way cache-first did.
      fetch(req, { cache: 'reload' }).then(function (res) {
        return putInCache(req, res);
      }).catch(function () {
        return caches.match(req).then(function (cached) {
          return cached || caches.match('./index.html');
        });
      })
    );
    return;
  }

  // Everything else (sprites, backgrounds, icons, manifest): cache-first
  // with a background refresh. These are content-addressed by filename
  // and change rarely relative to page markup, so instant-from-cache is
  // the right tradeoff -- especially for offline reading of a book a
  // child has already opened once.
  event.respondWith(
    caches.match(req).then(function (cached) {
      var network = fetch(req).then(function (res) {
        return putInCache(req, res);
      }).catch(function () {
        return cached;
      });
      return cached || network;
    })
  );
});
