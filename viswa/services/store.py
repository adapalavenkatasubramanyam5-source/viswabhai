import sqlite3
from pathlib import Path
from flask import current_app,g
GROUPS=('A+','A-','B+','B-','AB+','AB-','O+','O-')
def db():
    if 'db' not in g:
        uri=current_app.config['DATABASE_URL']; path=uri.removeprefix('sqlite:///')
        if not Path(path).is_absolute(): path=str(Path(current_app.instance_path)/path)
        Path(current_app.instance_path).mkdir(parents=True,exist_ok=True)
        g.db=sqlite3.connect(path); g.db.row_factory=sqlite3.Row; g.db.execute('PRAGMA foreign_keys=ON')
    return g.db
def init_store(app):
    if app.config['DATABASE_BACKEND']!='sqlite': raise RuntimeError('Only sqlite is configured; see README for AWS backend setup.')
    with app.app_context():
        db().executescript('''CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,name TEXT NOT NULL,password_hash TEXT NOT NULL,role TEXT NOT NULL,verified INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS donors(user_id TEXT PRIMARY KEY REFERENCES users(id),blood_group TEXT,city TEXT,available INTEGER DEFAULT 0,emergency_opt_in INTEGER DEFAULT 0,last_donation TEXT);
        CREATE TABLE IF NOT EXISTS requests(id TEXT PRIMARY KEY,user_id TEXT REFERENCES users(id),blood_group TEXT,city TEXT,units INTEGER,component TEXT DEFAULT 'Whole blood',emergency INTEGER DEFAULT 0,status TEXT DEFAULT 'Pending',created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS inventory(blood_group TEXT,component TEXT,units INTEGER DEFAULT 0,updated_at TEXT DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(blood_group,component));
        CREATE TABLE IF NOT EXISTS appointments(id TEXT PRIMARY KEY,donor_id TEXT REFERENCES users(id),scheduled_at TEXT,status TEXT DEFAULT 'Scheduled');
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT,actor TEXT,action TEXT,created_at TEXT DEFAULT CURRENT_TIMESTAMP);''')
        for group in GROUPS: db().execute("INSERT OR IGNORE INTO inventory(blood_group,component) VALUES(?,'Whole blood')",(group,))
        db().commit()
    @app.teardown_appcontext
    def close_db(error=None):
        conn=g.pop('db',None)
        if conn: conn.close()
def audit(actor,action):
    db().execute('INSERT INTO audit(actor,action) VALUES(?,?)',(actor,action)); db().commit()
