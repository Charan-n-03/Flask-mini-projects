# Create your Flask application here
# Routes: / (form), /thank-you, /submit (POST)
# TASK 1: redirect(url_for('thank_you')) after successful submit (not home)
# get_db_connection(), init_db()
# See README.md for complete code
from flask import Flask,render_template,url_for,flash,request,redirect,session,abort,make_response
from werkzeug.security import check_password_hash,generate_password_hash
from functools import wraps
from config import Config
import pymysql

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']

def get_db_connection():
    return pymysql.connect(
        host = app.config['MYSQL_HOST'],
        user = app.config['MYSQL_USER'],
        password = app.config['MYSQL_PASSWORD'],
        database = app.config['MYSQL_DATABASE'],
        port = app.config['MYSQL_PORT'],
        cursorclass = pymysql.cursors.DictCursor
    )
def init_db():
    con = get_db_connection()
    with con.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS app_user(
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) NOT NULL,
                password VARCHAR(200) NOT NULL,
                role VARCHAR(100) not null DEFAULT 'user'
            )
        """)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback(
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL,
                message text NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES login(id)
            )
            """
        )
    con.commit()
    con.close()


def require_login(f):
    @wraps(f)
    def warpped(*args,**kwargs):
        if 'username' not in session:
            flash('Login to access','error')
            return redirect(url_for('login')),200
        return f(*args,**kwargs),200
    return warpped

def require_admin(f):
    @wraps(f)
    def warpped(*args,**kwargs):
        if session.get('role') != 'admin':
            return abort(404),404
        return f(*args,**kwargs)
    return warpped 

@app.errorhandler(404)
def page_not_found(e):
    """Custom 404 — pass logged_in flag explicitly so the template
    never depends on session directly inside an error context."""
    logged_in = 'user_id' in session
    resp = make_response(
        render_template('errors/404.html', logged_in=logged_in),
        404,
    )
    return resp

@app.route('/')
@require_login
def home():
    return render_template('index.html')

@app.route('/thank-you')
@require_login
def thank_you():
    return render_template('thank_you.html'),200

@app.route('/submit',methods = ['POST'])
@require_login 
def submit():
    name = request.form.get('name','').strip()
    email = request.form.get('email','').strip()
    message = request.form.get('message','')
    if not name or not email or not message:
        flash("All fields should be filled",'error')
        return redirect(url_for('home'))
    user_id = session.get('user_id')
    con = get_db_connection()
    with con.cursor() as cur:
        cur.execute(
            "INSERT INTO feedback (name,email,message) VALUES(%s,%s,%s)",
            (name, email, message),
        )
    con.commit()
    con.close()
    flash('Feedback submission successful','success')
    return redirect(url_for('thank_you'))
    

@app.route('/login',methods = ['POST','GET'])
def login():
    if request.method=='POST':
        username = request.form.get('username','').strip()
        password = request.form.get('password','').strip()

        con = get_db_connection()
        try:
            with con.cursor() as cur:
                sql = "SELECT * FROM app_user where username = %s;"
                cur.execute(sql,(username,))
                user = cur.fetchone()

            if user:
                if check_password_hash(user['password'], password):
                    session['logged_in'] = True
                    session['username'] = user['username']
                    session['user_id'] = user['id']
                    session['role'] = user['role']
                    flash('Login successful.','success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('password incorrect','error')
                    return redirect(url_for('login'))
            else:
                flash('user not found','error')
                return redirect(url_for('login'))
        finally:
            con.close()
    return render_template('login.html')


@app.route('/logout')
@require_login
def logout():
    session.clear()
    flash('You have been logged out','success')
    return redirect(url_for('login'))    

@app.route('/dashboard')
@require_login
def dashboard():
    return render_template('dashboard.html')

@app.route('/admin')
@require_login
@require_admin
def admin():
    return render_template('admin.html')
    
    
if __name__ == '__main__':
    init_db()
    app.run(debug = True)