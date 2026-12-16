import re,secrets
from flask import Blueprint,render_template,request,redirect,url_for,flash,session
from werkzeug.security import generate_password_hash,check_password_hash
from services.store import db,audit,GROUPS
auth_bp=Blueprint('auth',__name__)
@auth_bp.route('/register',methods=['GET','POST'])
def register():
    selected_role=request.args.get('role','donor')
    if selected_role not in ('donor','recipient','staff'): selected_role='donor'
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password',''); role=request.form.get('role',''); group=request.form.get('blood_group',''); city=request.form.get('city','').strip()
        if len(name)<2 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+',email) or len(password)<12 or role not in ('donor','recipient','staff') or (role=='donor' and (group not in GROUPS or not city)):
            flash('Check details. Password must be at least 12 characters; donors need blood group and city.','error'); return render_template('register.html',groups=GROUPS,selected_role=request.form.get('role','donor'))
        uid=secrets.token_urlsafe(16)
        try:
            db().execute('INSERT INTO users(id,email,name,password_hash,role,verified) VALUES(?,?,?,?,?,1)',(uid,email,name,generate_password_hash(password),role));
            if role=='donor': db().execute('INSERT INTO donors(user_id,blood_group,city) VALUES(?,?,?)',(uid,group,city))
            db().commit(); audit(uid,'registered'); flash('Account created. Sign in to continue.'); return redirect(url_for('auth.login'))
        except Exception: db().rollback(); flash('That email may already be registered.','error')
    return render_template('register.html',groups=GROUPS,selected_role=selected_role)
@auth_bp.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        row=db().execute('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)).fetchone()
        if row and check_password_hash(row['password_hash'],request.form.get('password','')):
            session.clear(); session['user_id']=row['id']; session['name']=row['name']; session['role']=row['role']; audit(row['id'],'login'); return redirect(url_for('core.dashboard'))
        flash('Email or password is incorrect.','error')
    return render_template('login.html')
@auth_bp.post('/logout')
def logout(): session.clear(); return redirect(url_for('core.home'))
@auth_bp.route('/forgot-password',methods=['GET','POST'])
def forgot():
    if request.method=='POST': flash('If the account exists, reset instructions will be sent when email delivery is configured.'); return redirect(url_for('auth.login'))
    return render_template('forgot.html')
