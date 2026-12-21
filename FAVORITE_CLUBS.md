# TableRadar directory

Live tables, My clubs and Favorites use the same directory and access controls. The web UI, illustrations and local font licenses are in lobby/. The Live tables and Favorites artwork has responsive WebP exports, with a shared SVG radar mark. Club crests, platform marks and the My clubs banner use artwork from the design references. Crests are decorative defaults by platform.

- Each row star saves its own table ID in favoriteTables. Favorites shares the live list layout and only includes those IDs while they are live. Previously starred clubs remain in favoriteClubs and appear first in the club picker. They do not select individual tables. My clubs is an independent, self-managed list in myClubs, initially empty. No membership is inferred from a star and adding a club never sends a join request.
- Add club searches the authorized catalogue, including approved clubs with no open tables when available. View tables scopes the live list by stable key. An unrelated club with the same name cannot match that key.
- The server validates each list independently (100 per club list, unique positive IDs for tables) in the existing CSRF-protected account preferences. A previous client omitting a list preserves it. Guest preferences stay in local storage. No schema migration is required.
- Club cards count all live tables and occupied seats on this page's dataset, even when paginated. The mobile filter sheet stages changes until Apply. Reset does not clear lists. Game types combine with OR, including double board. Table filters use original blind units. Indicative USDT values use the existing USD feed or override with a displayed 1:1 assumption.
- Run the unittest suite with FRIENDS_PREVIEW_ENABLED=false. Preview tests switch this on explicitly.
