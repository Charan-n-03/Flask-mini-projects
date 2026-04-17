# Create your Flask application here
# Routes: / (form), /thank-you, /submit (POST)
# TASK 1: redirect(url_for('thank_you')) after successful submit (not home)
# get_db_connection(), init_db()
# See README.md for complete code
from flask import Flask,render_template,url_for,flash,request,redirect,session,abort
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
    def decorator_func(*args,**kwargs):
        if 'username' not in session:
            flash('Login to access','error')
            return redirect(url_for('login'))
        return f(*args,**kwargs)
    return decorator_func

def require_admin(f):
    @wraps(f)
    def decorator_func(*args,**kwargs):
        if session.get('role') != 'admin':
            return abort(404)
        return f(*args,**kwargs)
    return decorator_func 

@app.errorhandler(404)
def page_not_found(error):
    return render_template('errors/404.html'), 404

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
    name = session.get('username','')
    return render_template('dashboard.html',username = name)

@app.route('/admin')
@require_login
@require_admin
def admin():
    return render_template('admin.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if not username or not password:
            flash('Username and password are required', 'error')
            return redirect(url_for('signup'))
        con = get_db_connection()
        try:
            with con.cursor() as cur:
                cur.execute("SELECT id FROM app_user WHERE username = %s", (username,))
                if cur.fetchone():
                    flash('That username is already taken', 'error')
                    return redirect(url_for('signup'))
                cur.execute(
                    "INSERT INTO app_user (username, password) VALUES (%s, %s)",
                    (username, generate_password_hash(password)),
                )
            con.commit()
        finally:
            con.close()
        flash('Account created. You can log in.', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')

if __name__ == '__main__':
    init_db()
    app.run(debug = True)