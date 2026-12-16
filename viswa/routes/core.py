import secrets
from flask import Blueprint,render_template,request,redirect,url_for,flash,session,Response
from services.store import db,GROUPS,audit
from services.security import login_required,roles_required
core_bp=Blueprint('core',__name__)
@core_bp.get('/')
def home():
    return render_template('home.html',groups=db().execute('SELECT * FROM inventory ORDER BY blood_group').fetchall(),donors=db().execute('SELECT count(*) n FROM donors').fetchone()['n'],requests=db().execute('SELECT count(*) n FROM requests').fetchone()['n'])
@core_bp.get('/dashboard')
@login_required
def dashboard():
    role=session['role']; data={}
    if role=='donor': data['profile']=db().execute('SELECT * FROM donors WHERE user_id=?',(session['user_id'],)).fetchone()
    if role=='recipient': data['requests']=db().execute('SELECT * FROM requests WHERE user_id=? ORDER BY created_at DESC',(session['user_id'],)).fetchall()
    if role in ('staff','admin'):
        data['inventory']=db().execute('SELECT * FROM inventory ORDER BY blood_group').fetchall()
        data['requests']=db().execute('SELECT r.*,u.name FROM requests r JOIN users u ON u.id=r.user_id ORDER BY r.created_at DESC').fetchall()
        data['donors']=db().execute('SELECT d.*,u.name FROM donors d JOIN users u ON u.id=d.user_id').fetchall()
    return render_template('dashboard.html',role=role,data=data,groups=GROUPS)
@core_bp.route('/request',methods=['GET','POST'])
@roles_required('recipient')
def request_blood():
    if request.method=='POST':
        group=request.form.get('blood_group'); city=request.form.get('city','').strip(); units=request.form.get('units','');
        try: units=int(units)
        except ValueError: units=0
        if group not in GROUPS or not city or not 1<=units<=20: flash('Enter a valid group, city, and 1–20 units.','error')
        else:
            db().execute('INSERT INTO requests(id,user_id,blood_group,city,units,emergency) VALUES(?,?,?,?,?,?)',(secrets.token_urlsafe(12),session['user_id'],group,city,units,int(request.form.get('emergency')=='1'))); db().commit(); audit(session['user_id'],'blood request created'); flash('Request submitted for staff review.')
        return redirect(url_for('core.dashboard'))
    return render_template('request.html',groups=GROUPS)
@core_bp.post('/donor/availability')
@roles_required('donor')
def availability():
    db().execute('UPDATE donors SET available=?,emergency_opt_in=? WHERE user_id=?',(int(request.form.get('available')=='1'),int(request.form.get('opt_in')=='1'),session['user_id'])); db().commit(); flash('Donor preferences saved.'); return redirect(url_for('core.dashboard'))
@core_bp.post('/staff/request/<rid>/<decision>')
@roles_required('staff','admin')
def decision(rid,decision):
    if decision not in ('approve','reject'): return ('Invalid action',400)
    status='Approved' if decision=='approve' else 'Rejected'
    db().execute('UPDATE requests SET status=? WHERE id=? AND status="Pending"',(status,rid)); db().commit(); audit(session['user_id'],f'{status.lower()} request {rid}'); flash(f'Request {status.lower()}.'); return redirect(url_for('core.dashboard'))
@core_bp.post('/staff/inventory')
@roles_required('staff','admin')
def inventory():
    group=request.form.get('blood_group'); component=request.form.get('component','Whole blood'); delta=request.form.get('delta','')
    try: delta=int(delta)
    except ValueError: delta=0
    row=db().execute('SELECT units FROM inventory WHERE blood_group=? AND component=?',(group,component)).fetchone()
    if group not in GROUPS or not row or row['units']+delta<0 or delta==0: flash('Select a valid stock change.','error')
    else: db().execute('UPDATE inventory SET units=units+?,updated_at=CURRENT_TIMESTAMP WHERE blood_group=? AND component=?',(delta,group,component)); db().commit(); audit(session['user_id'],f'inventory {group} change {delta}'); flash('Inventory updated.')
    return redirect(url_for('core.dashboard'))
@core_bp.get('/reports/inventory.csv')
@roles_required('staff','admin')
def report():
    rows=db().execute('SELECT blood_group,component,units,updated_at FROM inventory ORDER BY blood_group').fetchall()
    body='blood_group,component,units,updated_at\n'+''.join(','.join(str(r[k]) for k in ('blood_group','component','units','updated_at'))+'\n' for r in rows)
    return Response(body,mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=bloodbridge-inventory.csv'})
