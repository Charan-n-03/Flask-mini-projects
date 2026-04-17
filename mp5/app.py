# Create your Flask application here
# Routes: / (form), /feedback (list), /submit (POST)
# get_db_connection(), init_db()
# See README.md for complete code
import pymysql
from flask import Flask, render_template, request, redirect, url_for, flash
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

def get_db_connection():
    return pymysql.connect(
        host=app.config['MYSQL_HOST'],
        user=app.config['MYSQL_USER'],
        password=app.config['MYSQL_PASSWORD'],
        database=app.config['MYSQL_DATABASE'],
        port=app.config['MYSQL_PORT'],
        cursorclass=pymysql.cursors.DictCursor
    )

def init_db():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(150) NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/feedback')
def feedback():
    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM feedback ORDER BY created_at DESC")
        entries = cur.fetchall()
    conn.close()
    return render_template('feedback.html', entries=entries)

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    message = request.form.get('message', '').strip()

    if not name or not email or not message:
        flash('All fields are required.', 'error')
        return redirect(url_for('home'))

    conn = get_db_connection()
    with conn.cursor() as cur:
        cur.execute("INSERT INTO feedback (name, email, message) VALUES (%s, %s, %s)", (name, email, message))
    conn.commit()
    conn.close()
    
    flash('Feedback saved successfully!', 'success')
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)


