import json
from fastapi.testclient import TestClient

from job_radar.platform import accounts, email_verification as verification, sessions
from job_radar.platform.security import Vault, password_hash
from job_radar.platform.store import Store
from job_radar.web.app import create_app
from test_dashboard import PASSWORD, platform, sign_in


def latest_verification_token(db, key, email):
    with Store(db) as store:
        row = store.db.execute(
            "SELECT v.token_ciphertext FROM email_verifications v JOIN users u ON u.id=v.user_id WHERE u.email=? ORDER BY v.requested_at DESC LIMIT 1",
            (email,),
        ).fetchone()
    return json.loads(Vault(key).fernet.decrypt(row[0].encode()).decode())[3]


def test_env_default_fails_closed_and_dashboard_overrides(platform, monkeypatch):
    db, key, alice, bob = platform
    monkeypatch.delenv('JOB_RADAR_REQUIRE_ADMIN_APPROVAL', raising=False)
    with Store(db) as store:
        assert accounts.require_admin_approval(store) is True
        assert accounts.registration_policy(store) == {'required': True, 'source': 'env', 'env_default': True}
    monkeypatch.setenv('JOB_RADAR_REQUIRE_ADMIN_APPROVAL', 'unexpected-value')
    with Store(db) as store:
        assert accounts.require_admin_approval(store) is True
    monkeypatch.setenv('JOB_RADAR_REQUIRE_ADMIN_APPROVAL', 'false')
    with Store(db) as store:
        assert accounts.require_admin_approval(store) is False
        assert accounts.registration_policy(store) == {'required': False, 'source': 'env', 'env_default': False}

    with TestClient(create_app(db, key)) as client:
        # Non-admin cannot change registration policy.
        bob_csrf = sign_in(client, 'bob@example.test')
        assert client.post('/admin/registration-policy', data={'csrf': bob_csrf, 'require_admin_approval': 'true'}).status_code == 403

    with TestClient(create_app(db, key)) as client:
        csrf = sign_in(client)
        assert 'Automatic approval' in client.get('/admin').text
        # CSRF + origin + recent auth enforced.
        assert client.post('/admin/registration-policy', data={'csrf': 'wrong', 'require_admin_approval': 'true'}).status_code == 403
        assert client.post('/admin/registration-policy', data={'csrf': csrf, 'require_admin_approval': 'true'}, headers={'Origin': 'https://evil.test'}).status_code == 403
        with Store(db) as store, store.transaction():
            store.db.execute("UPDATE session_devices SET authenticated_at=0 WHERE user_id=?", (alice,))
        assert client.post('/admin/registration-policy', data={'csrf': csrf, 'require_admin_approval': 'true'}).status_code == 428
        res = client.post('/admin/registration-policy', data={'csrf': csrf, 'require_admin_approval': 'true', 'current_password': PASSWORD}, follow_redirects=False)
        assert res.status_code == 303 and res.headers['location'] == '/admin?view=pending&saved=1'

    with Store(db) as store:
        assert accounts.require_admin_approval(store) is True
        assert accounts.registration_policy(store) == {'required': True, 'source': 'dashboard', 'env_default': False}


def test_auto_approve_email_and_google_registrations_without_enabling_disabled(platform, monkeypatch):
    db, key, alice, _ = platform
    monkeypatch.setenv('JOB_RADAR_REQUIRE_ADMIN_APPROVAL', 'false')

    with TestClient(create_app(db, key)) as client:
        register_page = client.get('/register').text
        assert 'Verify your email and set a password to start using Job Radar.' in register_page
        assert 'wait for admin approval' not in register_page.lower()
        csrf = client.cookies['jr_login_csrf']
        assert client.post('/register', data={'csrf': csrf, 'email': 'newuser@example.test'}).status_code == 200
        token = latest_verification_token(db, key, 'newuser@example.test')
        verify = client.get('/verify-email?token=' + token, follow_redirects=False)
        assert verify.status_code == 303 and verify.headers['location'] == '/register/complete'
        complete_page = client.get('/register/complete')
        assert complete_page.status_code == 200
        complete_csrf = client.cookies['jr_login_csrf']
        done = client.post(
            '/register/complete',
            data={'csrf': complete_csrf, 'password': PASSWORD, 'password_confirmation': PASSWORD},
            follow_redirects=False,
        )
        assert done.status_code == 303 and done.headers['location'] == '/overview'
        assert 'jr_session' in client.cookies

    with Store(db) as store:
        row = store.db.execute("SELECT active, approval_status, email_verified_at FROM users WHERE email='newuser@example.test'").fetchone()
        assert row['active'] == 1 and row['approval_status'] == 'approved' and row['email_verified_at']

        # Authoritative Google signup activates immediately when approval is disabled.
        uid, active = accounts.google_signin(store, {'email': 'guser@example.test', 'sub': 'sub-auto-1', 'authoritative': True})
        assert active is True
        grow = store.db.execute('SELECT active, approval_status FROM users WHERE id=?', (uid,)).fetchone()
        assert grow['active'] == 1 and grow['approval_status'] == 'approved'

        # Disabled account is NEVER auto-enabled during Google sign-in.
        disabled_uid = accounts.create(store, 'blocked@example.test', password_hash(PASSWORD), password_enabled=True, approved=False, verified=True)
        with store.transaction():
            store.db.execute("UPDATE users SET active=0, approval_status='disabled' WHERE id=?", (disabled_uid,))
        try:
            accounts.google_signin(store, {'email': 'blocked@example.test', 'sub': 'sub-blocked', 'authoritative': True})
            raise AssertionError('Expected disabled account to stay rejected')
        except ValueError as exc:
            assert 'disabled' in str(exc).lower()


def test_approve_all_pending_approves_only_verified_waitlist(platform):
    db, key, alice, _ = platform
    vault = Vault(key)
    with Store(db) as store:
        # 2 verified pending registrations
        for addr in ('wait1@example.test', 'wait2@example.test'):
            verification.request(store, vault, addr)
            tok = latest_verification_token(db, key, addr)
            verification.complete(store, tok, password_hash(PASSWORD))
        # 1 unverified registration (must stay pending/unverified)
        verification.request(store, vault, 'unverified@example.test')
        # 1 disabled verified registration (must stay disabled)
        with store.transaction():
            dis = accounts.create(store, 'disabled@example.test', password_hash(PASSWORD), password_enabled=True, approved=False, verified=True)
            store.db.execute("UPDATE users SET approval_status='disabled', active=0 WHERE id=?", (dis,))

    with TestClient(create_app(db, key)) as client:
        csrf = sign_in(client)
        page = client.get('/admin?view=pending').text
        assert 'Approve all pending (2)' in page
        res = client.post('/admin/approve-all-pending', data={'csrf': csrf}, follow_redirects=False)
        assert res.status_code == 303 and res.headers['location'] == '/admin?view=pending&saved=1'

    with Store(db) as store:
        statuses = {r['email']: (r['active'], r['approval_status']) for r in store.db.execute('SELECT email, active, approval_status FROM users')}
        assert statuses['wait1@example.test'] == (1, 'approved')
        assert statuses['wait2@example.test'] == (1, 'approved')
        assert statuses['unverified@example.test'] == (0, 'pending')
        assert statuses['disabled@example.test'] == (0, 'disabled')
        queued = {r[0] for r in store.db.execute("SELECT recipient FROM approval_emails WHERE status='queued'")}
        assert {'wait1@example.test', 'wait2@example.test'} <= queued
