# TableRadar directory

Live tables, My clubs and Favorites use the same directory and access controls. The web UI, illustrations and local font licenses are in lobby/. The hero artwork, radar, crests and platform marks are slices of the supplied design references. Crests are decorative defaults by platform.

- The star beside a club follows it in Favorites across tables. Existing club stars remain in favoriteClubs. My clubs is an independent, self-managed list in myClubs, initially empty. No membership is inferred from a star and adding a club never sends a join request.
- Add club searches the authorized catalogue, including approved clubs with no open tables when available. View tables scopes the live list by stable key. An unrelated club with the same name cannot match that key.
- The server validates each list independently (100 per list) in the existing CSRF-protected account preferences. A previous client omitting a list preserves it. Guest preferences stay in local storage. No schema migration is required.
- Club cards count all live tables and occupied seats on this page's dataset, even when paginated. The mobile filter sheet stages changes until Apply. Reset does not clear lists. Table filters use original blind units. Indicative USDT values use the existing USD feed or override with a displayed 1:1 assumption.
- Run the unittest suite with FRIENDS_PREVIEW_ENABLED=false. Preview tests switch this on explicitly.
