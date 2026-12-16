from functools import wraps
from flask import session,redirect,url_for,flash,abort
from services.store import db
def login_required(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        if not session.get('user_id'): flash('Please sign in.'); return redirect(url_for('auth.login'))
        return fn(*args,**kwargs)
    return wrapped
def roles_required(*roles):
    def decorate(fn):
        @wraps(fn)
        @login_required
        def wrapped(*args,**kwargs):
            row=db().execute('SELECT role FROM users WHERE id=?',(session['user_id'],)).fetchone()
            if not row or row['role'] not in roles: abort(403)
            return fn(*args,**kwargs)
        return wrapped
    return decorate
