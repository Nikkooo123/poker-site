"""Directory contract. No production services or user accounts are contacted."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from directory_preferences import normalize_filters
from favorite_clubs import club_record
from views import public_table_name, render_public_page, render_public_card
from main import app


class LobbyTests(unittest.TestCase):
    def test_my_clubs_scope_is_an_independent_boolean(self):
        self.assertFalse(normalize_filters({})['myClubsOnly'])
        filters = normalize_filters(dict(myClubsOnly=True, favoriteTables=[7]))
        self.assertTrue(filters['myClubsOnly'])
        self.assertEqual(filters['favoriteTables'], [7])
        self.assertEqual(filters['myClubs'], [])
        for invalid in (1, 'true', [], None):
            with self.assertRaises(ValueError):
                normalize_filters(dict(myClubsOnly=invalid))

    def test_lists_are_independent(self):
        club = club_record(dict(club='Blue', network='xpoker'))
        other = club_record(dict(club='Green', network='pppoker'))
        for joined, starred in [([], [club]), ([club], []), ([club], [other]), ([club], [club])]:
            saved = normalize_filters(dict(myClubs=joined, favoriteClubs=starred))
            self.assertEqual(saved['myClubs'], joined)
            self.assertEqual(saved['favoriteClubs'], starred)
        self.assertEqual(normalize_filters(dict(favoriteClubs=[club]))['myClubs'], [])
        with self.assertRaises(ValueError):
            normalize_filters(dict(myClubs=[club, club]))

    def test_public_page_has_one_star_per_identified_table_and_no_header_star(self):
        table = dict(id=5, club='Blue', club_subscription_id=12, network='X-Poker', players='3/6',
                     table_name='Evening', blinds='1/2', currency='USD', game='PLO5')
        extra = dict(subscription_id=13, application='ClubGG', club_name='Quiet', owner_email='private@example.test')
        with patch.dict(os.environ, {'FRIENDS_PREVIEW_ENABLED':'true'}):
            html = render_public_page([table, dict(table, id=6, players='0/6')], clubs=[extra])
        self.assertEqual(html.count('class="table-star"'), 1)
        self.assertIn('class="club-caption">Club / Union</span>', html)
        self.assertIn('data-network="xpoker"', html)
        self.assertIn('Quiet', html)
        self.assertNotIn('private@example.test', html)
        for tab in ('live', 'my-clubs', 'favorites'):
            self.assertIn(f'data-tab="{tab}"', html)

    def test_player_ring_uses_seats_and_has_no_seam_when_full(self):
        def ring(players):
            html = render_public_card(dict(id=7, club='Blue', game='PLO5', players=players))
            self.assertIn(f'<span>{players}</span>', html)
            return html.split('class="seat-ring"', 1)[1].split('</svg>', 1)[0]

        full = ring('6/6')
        self.assertEqual(full.count('<circle'), 1)
        self.assertIn('url(#seat-fill)', full)
        self.assertNotIn('stroke-dasharray', full)
        for occupied, capacity in [(1, 5), (3, 6), (4, 9)]:
            partial = ring(f'{occupied}/{capacity}')
            self.assertIn(f'pathLength="{capacity}"', partial)
            self.assertIn(f'stroke-dasharray="{occupied} {capacity}"', partial)
        for empty in ('0/6', '0/0', '-/6'):
            self.assertNotIn('url(#seat-fill)', ring(empty))

    def test_name_and_detail_order(self):
        for name, game, expected in [
            ('PLO6 - VPIP 50%', 'PLO6', 'VPIP 50%'),
            ('PLO5 SPECIAL VPIP 60%', 'PLO5', 'SPECIAL VPIP 60%'),
            ('NLH - 6MAX VPIP 30%', 'NLH', '6MAX VPIP 30%'),
            ('PLO 4 – Omaha | DB', 'PLO4', 'Omaha | DB'),
            ('PLO50 private', 'PLO5', 'PLO50 private'),
            ('Deep NLH', 'NLH', 'Deep NLH'),
        ]:
            self.assertEqual(public_table_name(name, game), expected)
        html = render_public_card(dict(id=13, club='Blue', table_name='PLO5 - River', game='PLO5',
                                       players='2/5', tags='bomb', buyin='800', blinds='2/4', currency='GBP'), show_club=True, can_join=True)
        self.assertIn('>River</div>', html)
        self.assertIn('data-table-name="PLO5 - River"', html)
        self.assertEqual(html.count('class="buyin"'), 1)
        self.assertIn('>Min. 800</small>', html)
        self.assertLess(html.index('<strong>2/4</strong>'), html.index('class="tr-currency"'))
        columns = ['tr-feature-tags', 'stakes', 'blind-line', 'currency', 'tr-usd-equivalent',
                   'minimum', 'buyin', 'network']
        positions = [html.index(f'class="{name}"') for name in columns]
        self.assertEqual(positions, sorted(positions))
        no_buyin = render_public_card(dict(id=14, club='Blue', game='NLH', players='2/6'),
                                      show_club=True, can_join=True)
        self.assertIn('<div class="minimum"></div>', no_buyin)
        self.assertNotIn('class="buyin"', no_buyin)

    def test_join_contacts_and_public_copy(self):
        table = dict(id=42, club='Meadow', game='NLH', table_name='River',
                     players='3/6', affiliate_name='TableRadar Official Partner',
                     owner_telegram='https://t.me/test_owner')
        with patch('telegram_support.contact_url', return_value='/telegram/contact/42'):
            card = render_public_card(table, show_club=True, can_join=True)
            locked = render_public_card(table, show_club=True, can_join=False)
        self.assertIn('data-affiliate-url="/telegram/contact/42"', card)
        self.assertIn('data-owner-url="https://t.me/test_owner"', card)
        self.assertNotIn('/telegram/contact/42', locked)
        self.assertNotIn('test_owner', locked)
        html = render_public_page([])
        self.assertIn('TableRadar Official Partner', html)
        self.assertIn('Contact official partner', html)
        self.assertIn('Contact club owner', html)
        self.assertEqual(html.count('Find active poker tables'), 1)

    def test_table_favorites_are_independent_and_validated(self):
        clubs = [club_record(dict(club='Blue', network='xpoker'))]
        old = normalize_filters(dict(favoriteClubs=clubs))
        self.assertEqual(old['favoriteTables'], [])
        new = normalize_filters(dict(myClubs=clubs, favoriteTables=[12,16]))
        self.assertEqual(new['favoriteTables'], [12,16])
        self.assertEqual(new['myClubs'], clubs)
        for data in ([2,2], [True], [0], [-4], ['11'], [2**53], {'id':5}, None):
            with self.assertRaises(ValueError):
                normalize_filters(dict(favoriteTables=data))

    def test_retired_blinds_do_not_hide_matches_or_clear_other_preferences(self):
        for value in ('8', '15', '25', '30', '100', '200'):
            saved = normalize_filters(dict(minBlind=value, maxBlind='50', favoriteTables=[9], minPlayers='8'))
            self.assertEqual(saved['minBlind'], '')
            self.assertEqual(saved['maxBlind'], '50')
            self.assertEqual(saved['minPlayers'], '8')
            self.assertEqual(saved['favoriteTables'], [9])
            self.assertEqual(normalize_filters(dict(maxBlind=value))['maxBlind'], '')

    def test_static_directory_and_account_bound_lists(self):
        client = TestClient(app, base_url='https://testserver')
        for name in ('common.css','chat.css','site.css','workspaces.css','lobby.css','lobby.js',
                     'nunito-latin-700-normal.woff2','nunito-cyrillic-700-normal.woff2','clubs.webp','emerald-studio.webp','live-radar.webp','live-radar-330.webp','live-radar-660.webp','live-radar-1320.webp','radar-mark.svg'):
            self.assertEqual(client.get('/assets/lobby/' + name).status_code, 200)
        req = SimpleNamespace(session={})
        user = dict(username='User',email='user@example.test',table_filters={'myClubs':[]})
        html = render_public_page([], req, user)
        self.assertIn('data-filter-csrf="' + req.session['account_csrf'] + '"',html)
        self.assertIn('aria-label="Account menu"',html)
