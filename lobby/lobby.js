(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const all = s => Array.from(document.querySelectorAll(s));
  const body = document.body;
  const access = body.dataset.access === '1';
  const csrf = body.dataset.filterCsrf;
  const user = body.dataset.username;
  const server = JSON.parse(body.dataset.filters);
  const search = $('#club-search');
  const sheet = $('#filter-sheet');
  const filters = $('#filters');
  const picker = $('#picker');
  const actions = $('#club-actions');
  const mobile = matchMedia('(max-width:850px), (max-width:960px) and (max-aspect-ratio:2/3)');
  const rows = all('.table-row');
  const names = {pppoker:'PPPoker', pokerbros:'PokerBros', clubgg:'Club GG', xpoker:'X-Poker', unknown:'Other network'};
  const titles = {live:'Live tables', 'my-clubs':'My clubs', favorites:'Favorites'};
  const catalogue = JSON.parse(body.dataset.clubCatalogue);
  const known = new Map(catalogue.map(c => [c.key, c]));
  const byClub = new Map();
  const counts = new Map();
  const games = new Map();
  const sizes = new Map();
  for (const row of rows) {
    const {players, clubKey, game, tags} = row.dataset;
    const unit = row.querySelector('.tr-currency-unit');
    if (unit) row.querySelector('.extras').append(unit);
    const amount = row.querySelector('.stakes strong');
    amount.classList.toggle('long',amount.textContent.length > 5);
    amount.classList.toggle('very-long',amount.textContent.length > 8);
    const equivalent = row.querySelector('.tr-usd-equivalent');
    equivalent.classList.toggle('long',equivalent.textContent.length > 16);
    const [count, seats] = players.split('/').map(Number);
    counts.set(row, count || 0);
    sizes.set(row, seats === 2 ? 'heads_up' : seats > 2 ? 'multiway' : '');
    const formats = [game];
    if (tags.toLowerCase().split(',').some(t => ['double_board','double_board_bomb'].includes(t.trim()))) formats.push('DB');
    games.set(row, formats);
    if (!byClub.has(clubKey)) byClub.set(clubKey, []);
    byClub.get(clubKey).push(row);
  }

  const key = name => name + '_' + user;
  function read(name, fallback = null) {
    try { return localStorage.getItem(key(name)) ?? fallback; } catch { return fallback; }
  }
  function load(name, fallback) {
    try { return JSON.parse(read(name)) ?? fallback; } catch { return fallback; }
  }
  function write(name, value) {
    try { localStorage.setItem(key(name), value); return true; } catch { return false; }
  }
  function defaults() {
    return {activeGames:[], activeNetworks:[], tableSizes:[], minBlind:'', maxBlind:'', minPlayers:'', maxPlayers:'',
      search:'', myClubsOnly:false, usdMode:true, sortPlayersDir:'', sortBlindsDir:'', sortPriority:['players','blinds']};
  }
  function legacy() {
    return {...defaults(), activeGames:load('active_games',[]).filter(g => g !== '6+'),
      activeNetworks:load('active_networks',[]),tableSizes:load('table_sizes',[]),
      minBlind:read('blind_min_value',''),maxBlind:read('blind_max_value',''),minPlayers:read('players_min_value',''),
      maxPlayers:read('players_max_value',''),search:read('club_search',''),usdMode:read('usd_mode','1') === '1',
      sortPlayersDir:read('sort_players_dir',''),sortBlindsDir:read('sort_blinds_dir',''),
      sortPriority:load('sort_priority',['players','blinds']),favoriteClubs:load('favorite_clubs',[]),myClubs:[]};
  }
  const pending = read('table_filters_pending') === '1';
  const initial = (!pending && server) || load('lobby_v1', null) || legacy();
  const savedLive = defaults();
  let live = savedLive;
  for (const k of Object.keys(live)) live[k] = initial[k] ?? live[k];
  const listDefaults = () => ({activeGames:[], activeNetworks:[], search:'', liveOnly:false, order:'tables'});
  const views = {live, 'my-clubs':listDefaults(), favorites:{...defaults(),usdMode:savedLive.usdMode}};
  try {
    const previous = JSON.parse(sessionStorage.getItem(key('club_views')));
    if (previous && performance.getEntriesByType('navigation')[0]?.type === 'reload') {
      for (const tab of ['my-clubs','favorites']) Object.assign(views[tab],previous[tab]);
    }
    sessionStorage.removeItem(key('club_views'));
  } catch { /* Storage is optional in private browsing. */ }
  // Previously cached ranges can include limits no longer offered by the picker.
  const allowedBlinds = new Set(all('#blinds-min option').map(option => option.value));
  for (const state of [savedLive,views.favorites]) {
    for (const limit of ['minBlind','maxBlind']) if (!allowedBlinds.has(state[limit])) state[limit] = '';
  }
  function asMap(records) {
    return new Map((records || []).map(c => [c.key, known.get(c.key) || c]));
  }
  // A club bookmark from the previous directory does not identify an individual table.
  const previousClubs = asMap(initial.favoriteClubs);
  const tableIds = initial.favoriteTables ?? load('favorite_tables', []);
  const favorites = new Set(Array.isArray(tableIds) ? tableIds.filter(Number.isSafeInteger) : []);
  const mine = asMap(initial.myClubs);
  if (!access) savedLive.myClubsOnly = false;
  const records = map => Array.from(map.values(), ({key,name,network}) => ({key,name,network}));
  let view = 'live', scope = '', from = 'my-clubs', draft = null;
  let visible = Math.max(15, Number(window.trPageView?.expanded) || 15);
  let saving = false, waiting = false, timer, noticeTimer;
  function notice(message) {
    const box = $('#notice');
    const container = $('dialog[open]') || body;
    container.append(box);
    box.textContent = message;
    box.hidden = false;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => { box.hidden = true; }, 4200);
  }
  function payload() {
    return JSON.stringify({...savedLive, favoriteTables:[...favorites], favoriteClubs:records(previousClubs), myClubs:records(mine)});
  }
  async function flush() {
    if (!csrf || !waiting || saving) return;
    const data = payload();
    waiting = false;
    saving = true;
    try {
      const result = await fetch('/account/table-filters', {
        method:'POST', headers:{'X-CSRF-Token':csrf,'Content-Type':'application/json'},
        body:data, keepalive:new Blob([data]).size < 64000
      });
      if (!result.ok || !(await result.json()).saved) throw Error('save');
      if (!waiting && read('lobby_v1') === data) write('table_filters_pending','0');
    } catch {
      notice('Could not sync your lists. Check your connection and try again.');
    } finally {
      saving = false;
      if (waiting) flush();
    }
  }
  function save(immediate = false) {
    if (!write('lobby_v1', payload()) && !csrf) notice('Browser storage unavailable. Changes last until you leave this page.');
    if (!csrf) return;
    write('table_filters_pending','1');
    waiting = true;
    clearTimeout(timer);
    if (immediate) flush(); else timer = setTimeout(flush, 350);
  }
  window.addEventListener('pagehide', flush);
  document.addEventListener('visibilitychange', () => {if (document.hidden) flush();});
  window.addEventListener('online', () => { if (read('table_filters_pending') === '1') save(true); });
  if (pending && csrf) save(true);

  function toggle(list, value) {
    const index = list.indexOf(value);
    if (index === -1) list.push(value); else list.splice(index, 1);
  }
  function toggleMembership(club) {
    if (!access || !club) return;
    if (mine.has(club.key)) mine.delete(club.key);
    else if (mine.size < 100) mine.set(club.key, club);
    else { notice('You can save up to 100 clubs per list.'); return; }
    save(true);
    drawClubs();
  }
  function paintStar(row) {
    const button = row.querySelector('.table-star');
    if (!button) return;
    const active = favorites.has(Number(row.dataset.id));
    const label = row.querySelector('.table-name').textContent + ' · ' + row.dataset.club +
      ' · ' + row.querySelector('.stakes strong').textContent;
    button.setAttribute('aria-pressed', String(active));
    button.setAttribute('aria-label', active ? 'Remove ' + label + ' from Favorites' : 'Add ' + label + ' to Favorites');
  }
  $('#tables-wrap').addEventListener('click', e => {
    const star = e.target.closest('.table-star');
    if (!star) return;
    const row = star.closest('.table-row');
    const id = Number(row.dataset.id);
    if (!Number.isSafeInteger(id) || id <= 0) return;
    if (favorites.has(id)) favorites.delete(id); else favorites.add(id);
    paintStar(row);
    save(true);
    if (view === 'favorites') drawTables();
  });

  // Double Board is one of the selectable formats, never a requirement for the others.
  const gameCount = all('.game-filter-btn').length;
  const restrictGames = chosen => chosen.length > 0 && chosen.length < gameCount;
  function gameMatches(row, chosen) {
    return !restrictGames(chosen) || games.get(row).some(type => chosen.includes(type));
  }
  const matches = (text, term) => text.toLowerCase().includes(term.trim().toLowerCase());
  function matchesClub(c, term) {
    return matches([c.name, c.union, names[c.network]].join(' '), term);
  }
  function compareRows(a,b) {
    for (const sort of live.sortPriority) {
      const players = sort === 'players';
      const dir = players ? live.sortPlayersDir : live.sortBlindsDir;
      if (!dir) continue;
      if (!players && live.usdMode && !!a.dataset.usdBlind !== !!b.dataset.usdBlind) return a.dataset.usdBlind ? -1 : 1;
      const value = row => players ? counts.get(row) : Number(live.usdMode ? row.dataset.usdBlind : row.dataset.blind);
      const diff = value(a) - value(b);
      if (diff) return dir === 'asc' ? diff : -diff;
    }
    return 0;
  }
  function drawTables() {
    const filtered = rows.filter(row => {
      const {clubKey,club,network,blind} = row.dataset;
      const occupied = counts.get(row);
      return (view !== 'favorites' || favorites.has(Number(row.dataset.id))) &&
        (view !== 'live' || !live.myClubsOnly || mine.has(clubKey)) &&
        (!scope || clubKey === scope) && matches(club,live.search) && gameMatches(row,live.activeGames) &&
        (!live.activeNetworks.length || live.activeNetworks.includes(network)) &&
        (live.tableSizes.length !== 1 || live.tableSizes.includes(sizes.get(row))) &&
        (!live.minPlayers || occupied >= +live.minPlayers) && (!live.maxPlayers || occupied <= +live.maxPlayers) &&
        (!live.minBlind || +blind >= +live.minBlind) && (!live.maxBlind || +blind <= +live.maxBlind);
    }).sort(compareRows);
    const wrap = $('#tables-wrap');
    const showing = filtered.slice(0,visible);
    const shown = new Set(showing);
    for (const row of rows) row.hidden = !shown.has(row);
    for (const [i,row] of showing.entries()) {
      row.style.order = i;
      const amount = row.querySelector('.tr-usd-equivalent');
      amount.hidden = !live.usdMode || !amount.textContent;
    }
    // Keep screen-reader and tab order aligned with the displayed sort.
    if (showing.some((row,i) => wrap.children[i] !== row)) wrap.prepend(...showing);
    requestAnimationFrame(measureNames);
    const count = filtered.length;
    const total = element('b','',count + (count === 1 ? ' table' : ' tables'));
    const shownCount = element('span', count === showing.length ? 'all-shown' : '', ' · showing ' + showing.length);
    $('#table-count').replaceChildren(total, count ? shownCount : '');
    $('#load-more-btn').hidden = count <= visible;
    const empty = $('#table-empty');
    empty.hidden = count > 0;
    if (!count && view === 'favorites' && !rows.some(row => favorites.has(Number(row.dataset.id)))) {
      const link = element('a','','Live tables');
      link.href = '#live';
      empty.replaceChildren(element('h2','',favorites.size ? 'No favorite tables are live right now' : 'No favorite tables yet'),
        'Select the star on a table in ', link, ' to see it here.');
    } else if (!count && view === 'live' && live.myClubsOnly && !mine.size) {
      const link = element('a','','My clubs');
      link.href = '#my-clubs';
      empty.replaceChildren(element('h2','','No clubs added yet'), 'Open ', link, ' and select Add club to see its tables here.');
    } else if (!count && view === 'live' && live.myClubsOnly && !rows.some(row => mine.has(row.dataset.clubKey))) {
      empty.textContent = 'No live tables in your clubs right now.';
    } else if (!count) {
      empty.textContent = !rows.length || (scope && !byClub.has(scope)) ? 'No live tables right now.' : 'No matching tables. Try resetting your filters.';
    }
    for (const [name,dir] of [['players',live.sortPlayersDir],['blinds',live.sortBlindsDir]]) {
      const b = $('#sort-'+name);
      b.dataset.sort = dir;
      b.setAttribute('aria-label','Sort by '+name+(dir ? (dir === 'asc' ? ', ascending' : ', descending') : ''));
    }
  }
  function element(tag, cls, text) {
    const el = document.createElement(tag);
    el.className = cls;
    if (text != null) el.textContent = text;
    return el;
  }
  function platform(key) {
    const mark = element('i','platform ' + key);
    mark.setAttribute('aria-hidden','true');
    return mark;
  }
  function clubCard({club, tables, players, formats}) {
    const card = element('article','club-card');
    const head = element('div','card-head');
    const crest = element('i','crest ' + ({clubgg:'crown',pokerbros:'wave-shield',pppoker:'clover',xpoker:'ace'}[club.network] || 'ace'));
    const info = element('div','club-info');
    const sub = element('div','club-details');
    sub.append(platform(club.network),element('span','',names[club.network] + (club.union ? '  ·  ' + club.union : '')));
    info.append(element('h2','',club.name),sub);
    const menu = element('button','more','•••');
    menu.setAttribute('aria-label','Manage '+club.name);
    menu.setAttribute('aria-haspopup','dialog');
    menu.onclick = () => {
      $('#actions-title').textContent = club.name;
      $('#membership-action').onclick = () => {actions.close(); toggleMembership(club);};
      actions.showModal();
    };
    head.append(crest,info,menu);
    const stats = element('div','stats' + (tables ? '' : ' quiet'));
    const active = element('span',''), seated = element('span','');
    active.append(element('b','',tables),tables === 1 ? ' Live table' : ' Live tables');
    seated.append(element('b','',players),players === 1 ? ' Player' : ' Players');
    stats.append(active,seated);
    const foot = element('div','card-foot');
    const labels = element('div','formats');
    for (const game of formats) {
      const badge = element('span','',game);
      badge.dataset.game = game;
      labels.append(badge);
    }
    const open = element('button','view-tables','View tables →');
    open.onclick = () => {location.hash = 'live/' + encodeURIComponent(club.key) + '/' + view;};
    foot.append(labels,open);
    card.append(head,stats,foot);
    return card;
  }
  function drawClubs() {
    const state = views[view];
    const saved = mine;
    const results = [];
    if (access) for (const c of saved.values()) {
      const group = byClub.get(c.key) || [];
      if (!matchesClub(c,state.search) || (state.activeNetworks.length && !state.activeNetworks.includes(c.network)) ||
          (state.liveOnly && !group.length) || (restrictGames(state.activeGames) && !group.some(row => gameMatches(row,state.activeGames)))) continue;
      results.push({club:c,tables:group.length,players:group.reduce((n,row) => n+counts.get(row),0),
        formats:new Set(group.flatMap(row => games.get(row)))});
    }
    if (state.order === 'recent') results.reverse();
    else results.sort((a,b) => (state.order === 'name' ? 0 : b[state.order]-a[state.order]) || a.club.name.localeCompare(b.club.name));
    $('#club-grid').replaceChildren(...results.map(clubCard));
    requestAnimationFrame(measureNames);
    const empty = $('#club-empty');
    empty.hidden = !!results.length;
    empty.replaceChildren();
    if (results.length) return;
    if (!access) {
      const link = element('a','',csrf ? 'Verify your account' : 'Sign in');
      link.href = csrf ? '/verify-account' : '/signin_login';
      empty.append(link,' to view clubs.');
    } else if (saved.size) empty.textContent = 'No matching clubs. Try resetting your filters.';
    else empty.append(element('h2','','Your clubs will appear here'),'Use Add club to find a club you play in.');
  }

  function drawChoices() {
    const list = $('#choices');
    const options = catalogue.filter(c => matchesClub(c, $('#picker-search').value));
    options.sort((a,b) => Number(previousClubs.has(b.key)) - Number(previousClubs.has(a.key)));
    list.replaceChildren();
    if (!options.length) list.append(element('p','',catalogue.length ? 'No clubs match your search.' : 'No clubs available right now.'));
    for (const club of options) {
      const row = element('div','choice');
      const info = element('div','');
      info.append(element('strong','',club.name),element('small','',names[club.network]+(club.union ? ' · '+club.union : '')));
      if (previousClubs.has(club.key)) info.append(element('small','previous-club','Previously starred club'));
      const add = element('button','');
      const update = () => {
        const added = mine.has(club.key);
        add.textContent = added ? '✓ Added' : '+ Add';
        add.setAttribute('aria-pressed', String(added));
        add.setAttribute('aria-label',(added ? 'Remove ' : 'Add ')+club.name+(added ? ' from' : ' to')+' My clubs');
      };
      update();
      add.onclick = () => {toggleMembership(club); update();};
      row.append(platform(club.network),info,add);
      list.append(row);
    }
  }
  $('#add-club').onclick = () => {
    $('#picker-search').value = '';
    drawChoices();
    picker.showModal();
    $('#picker-search').focus();
  };
  $('#picker-search').oninput = drawChoices;

  const ranges = {'blinds-min':'minBlind','blinds-max':'maxBlind','players-min':'minPlayers','players-max':'maxPlayers'};
  function paintControls() {
    const s = draft || views[view];
    for (const btn of all('.game-filter-btn')) btn.setAttribute('aria-pressed',String(s.activeGames.includes(btn.dataset.game)));
    for (const box of all('.networks input')) box.checked = s.activeNetworks.includes(box.value);
    let applied = s.activeGames.length + s.activeNetworks.length;
    const showMine = view === 'live' && access && !scope;
    $('#mine-toggle').hidden = !showMine;
    $('#mine-only').checked = showMine && s.myClubsOnly;
    if ($('#mine-only').checked) applied++;
    if (view !== 'my-clubs') {
      for (const [id,k] of Object.entries(ranges)) {
        $('#'+id).value = s[k];
        if (s[k]) applied++;
      }
      for (const btn of all('[data-size]')) btn.setAttribute('aria-pressed',String(s.tableSizes.includes(btn.dataset.size)));
      if (s.tableSizes.length === 1) applied++;
      $('#usd-mode').checked = $('#mobile-usd').checked = s.usdMode;
    } else {
      $('#live-only').checked = s.liveOnly;
      $('#club-sort').value = s.order;
      if (s.liveOnly) applied++;
    }
    $('#open-filters').classList.toggle('applied', !!applied);
  }
  function redraw() {
    paintControls();
    if (view === 'my-clubs') drawClubs(); else drawTables();
  }
  function changed() {
    if (draft) {paintControls();return;}
    search.value = views[view].search;
    visible = 15;
    window.trPageView?.setExpanded(visible);
    redraw();
    if (view === 'live' && !scope) save();
  }
  for (const b of all('.game-filter-btn')) b.onclick = () => {toggle((draft||views[view]).activeGames,b.dataset.game); changed();};
  for (const b of all('.networks input')) b.onchange = () => {toggle((draft||views[view]).activeNetworks,b.value); changed();};
  for (const b of all('[data-size]')) b.onclick = () => {toggle((draft||live).tableSizes,b.dataset.size); changed();};
  for (const [id,k] of Object.entries(ranges)) {
    $('#'+id).onchange = e => {
      const s = draft || live;
      s[k] = e.target.value;
      const suffix = k.slice(3);
      if (s['min'+suffix] && s['max'+suffix] && +s['min'+suffix] > +s['max'+suffix]) s[(k.startsWith('min')?'max':'min')+suffix]='';
      changed();
    };
  }
  $('#mine-only').onchange = e => {(draft || live).myClubsOnly = e.target.checked; changed();};
  $('#live-only').onchange = e => {(draft||views[view]).liveOnly=e.target.checked; changed();};
  $('#club-sort').onchange = e => {(draft||views[view]).order=e.target.value; changed();};
  $('#usd-mode').onchange = $('#mobile-usd').onchange = e => {live.usdMode=e.target.checked;changed();};
  search.oninput = () => {views[view].search=search.value;changed();};
  $('#clear-filters').onclick = () => {
    Object.assign(draft||views[view],view === 'my-clubs' ? listDefaults() : {...defaults(),usdMode:live.usdMode});
    changed();
  };
  for (const [col,k] of [['players','sortPlayersDir'],['blinds','sortBlindsDir']]) {
    $('#sort-'+col).onclick = () => {
      live[k] = ({'':'desc',desc:'asc',asc:''})[live[k]];
      live.sortPriority = [col,...live.sortPriority.filter(s => s !== col)];
      changed();
    };
  }
  $('#load-more-btn').onclick = () => {visible += 15; window.trPageView?.setExpanded(visible); drawTables();};
  function arrange() {
    if (!mobile.matches && sheet.open) sheet.close();
    (mobile.matches ? sheet : $('#desktop-filters')).append(filters);
    if (mobile.matches) $('.search-line').after($('#table-count'));
    else $('#sort-players').after($('#table-count'));
    // Keep one buy-in per table across screen rotations and layout changes.
    for (const amount of all(mobile.matches ? '.minimum .buyin' : '.extras .buyin')) {
      const row = amount.closest('.table-row');
      row.querySelector(mobile.matches ? '.extras' : '.minimum').prepend(amount);
    }
  }
  mobile.addEventListener('change',arrange);
  $('#open-filters').onclick = () => {
    draft = structuredClone(views[view]);
    paintControls();
    sheet.showModal();
    sheet.scrollTop = 0;
  };
  sheet.addEventListener('close', () => {draft=null;paintControls();});
  $('#apply-filters').onclick = () => {
    Object.assign(views[view],draft);
    draft = null;
    sheet.close();
    changed();
  };
  filters.querySelector('.close').onclick = () => sheet.close();
  for (const dialog of all('dialog')) {
    if (dialog !== sheet) dialog.querySelector('.close').onclick = () => dialog.close();
    dialog.addEventListener('click', e => {
      if (e.target !== dialog) return;
      const r = dialog.getBoundingClientRect();
      if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
    });
  }
  function navigate(event) {
    for (const d of all('dialog[open]')) d.close();
    $('#table-name-tip').hidden = true;
    draft = null;
    const [route,id,origin] = location.hash.slice(1).split('/');
    view = Object.hasOwn(titles,route) ? route : 'live';
    body.dataset.view = view;
    scope = '';
    views.live = savedLive;
    live = view === 'favorites' ? views.favorites : savedLive;
    if (view === 'live' && id && access) {
      try {scope = decodeURIComponent(id);} catch {scope='';}
      from = origin === 'favorites' ? 'favorites' : 'my-clubs';
      const club = known.get(scope) || mine.get(scope) || previousClubs.get(scope);
      if (!club) scope = '';
      else {
        $('#club-scope strong').textContent = club.name;
        $('#back-clubs').textContent = '← '+titles[from];
        live = views.live = {...defaults(),usdMode:savedLive.usdMode};
      }
    }
    $('#club-scope').hidden = !scope;
    $('#page-heading').textContent = titles[view];
    document.title = titles[view] + ' · TableRadar';
    search.placeholder = {live:'Search club','my-clubs':'Search my clubs',favorites:'Search favorites'}[view];
    search.setAttribute('aria-label',search.placeholder);
    search.value = views[view].search;
    $('#add-club').hidden = view !== 'my-clubs' || !access;
    for (const t of all('[data-tab]')) {
      if (t.dataset.tab === view) t.setAttribute('aria-current','page'); else t.removeAttribute('aria-current');
    }
    if (event) {window.scrollTo(0,0); visible=15;}
    redraw();
  }
  $('#back-clubs').onclick = () => {location.hash=from;};
  $('#show-all').onclick = () => {location.hash='live';};
  window.addEventListener('hashchange',navigate);
  window.addEventListener('tr-page-view-restored', () => {visible=window.trPageView?.expanded || 15; redraw();});
  arrange();
  rows.forEach(paintStar);
  navigate();

  // The shortened single-line name always has a full, accessible version on tap or focus.
  const nameTip = $('#table-name-tip');
  let activeName, activeNameY;
  function closeName() {
    nameTip.hidden = true;
    activeName = null;
  }
  function showName(target) {
    const box = target.getBoundingClientRect();
    activeName = target;
    activeNameY = box.top;
    nameTip.textContent = target.textContent;
    nameTip.hidden = false;
    nameTip.style.left = Math.max(8,Math.min(box.left,innerWidth-nameTip.offsetWidth-8)) + 'px';
    nameTip.style.top = (box.bottom + nameTip.offsetHeight + 12 < innerHeight ?
      box.bottom + 6 : Math.max(8,box.top - nameTip.offsetHeight - 6)) + 'px';
  }
  function measureNames() {
    const targets = view === 'my-clubs'
      ? all('.club-info h2, .club-details span')
      : all('.table-row:not([hidden]) :is(.table-name, .club-title strong, .union):not([data-name-help]), #club-scope:not([hidden]) strong');
    const clipped = targets.map(t => t.scrollWidth > t.clientWidth);
    targets.forEach((t,i) => {
      t.classList.toggle('clipped-name', clipped[i]);
      if (clipped[i]) {t.tabIndex = 0; t.setAttribute('role','button');}
      else {t.removeAttribute('tabindex'); t.removeAttribute('role');}
    });
  }
  for (const event of ['pointerover','focusin','click']) document.addEventListener(event, e => {
    const target = e.target.closest('.clipped-name');
    if (target) showName(target);
    else if (event !== 'pointerover') closeName();
  });
  document.addEventListener('pointerout', e => {if (e.pointerType === 'mouse' && e.target === activeName) closeName();});
  document.addEventListener('focusout', e => {if (e.target === activeName) closeName();});
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeName();
    if (['Enter',' '].includes(e.key) && e.target.matches('.clipped-name')) {
      e.preventDefault(); showName(e.target);
    }
  });
  window.addEventListener('scroll', () => {
    if (activeName && Math.abs(activeName.getBoundingClientRect().top - activeNameY) > 1) closeName();
  },true);
  window.addEventListener('resize',() => {closeName();measureNames();});
  document.fonts.ready.then(measureNames);

  // Do not interrupt input, a menu, contacts, mobile filters or a pending preference write.
  const started = Date.now();
  let lastInput = started;
  for (const name of ['pointerdown','keydown','input','wheel','touchmove']) {
    document.addEventListener(name, () => {lastInput=Date.now();},{passive:true});
  }
  function refresh() {
    if (document.hidden || Date.now()-started < 60000 || Date.now()-lastInput < 8000 || saving || waiting ||
        $('dialog[open],details[open],.tr-chat-box:not([hidden]),[popover]:popover-open') ||
        document.activeElement?.matches('input,select,textarea,[contenteditable]')) return;
    if (view !== 'live') {
      try {sessionStorage.setItem(key('club_views'),JSON.stringify({'my-clubs':views['my-clubs'],favorites:views.favorites}));} catch {}
    }
    location.reload();
  }
  setInterval(refresh,5000);
  document.addEventListener('visibilitychange',refresh);
})();
