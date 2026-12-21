"""Directory contract. No production services or user accounts are contacted."""
import os
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from directory_preferences import normalize_filters
from favorite_clubs import club_record
from views import render_public_page
from main import app


class LobbyTests(unittest.TestCase):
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
        self.assertEqual(html.count('class="tr-club-fav-toggle"'), 1)
        self.assertIn('class="club-caption">Club / Union</span>', html)
        self.assertIn('data-network="xpoker"', html)
        self.assertIn('Quiet', html)
        self.assertNotIn('private@example.test', html)
        for tab in ('live', 'my-clubs', 'favorites'):
            self.assertIn(f'data-tab="{tab}"', html)

    def test_static_directory_and_account_bound_lists(self):
        client = TestClient(app, base_url='https://testserver')
        for name in ('lobby.css','lobby.js','clubs.webp','live.webp','compact.webp','radar.webp'):
            self.assertEqual(client.get('/assets/lobby/' + name).status_code, 200)
        req = SimpleNamespace(session={})
        user = dict(username='User',email='user@example.test',table_filters={'myClubs':[]})
        html = render_public_page([], req, user)
        self.assertIn('data-filter-csrf="' + req.session['account_csrf'] + '"',html)
        self.assertIn('aria-label="Account menu"',html)
