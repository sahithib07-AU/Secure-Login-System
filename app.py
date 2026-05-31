from flask import Flask, request
import sqlite3
import bcrypt

app = Flask(__name__)

# Create database and users table
conn = sqlite3.connect('users.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password BLOB
)
''')

conn.commit()
conn.close()


@app.route('/')
def home():
    return """
    <h1>Secure Login System</h1>

    <a href='/register'>Register</a><br><br>

    <a href='/login'>Login</a>
    """


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Input validation
        if not username or not password:
            return "<h3>Username and Password cannot be empty!</h3>"

        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        )

        try:
            conn = sqlite3.connect('users.db')
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )

            conn.commit()
            conn.close()

            return "<h3>User Registered Successfully!</h3>"

        except sqlite3.IntegrityError:
            return "<h3>Username already exists!</h3>"

    return """
    <h2>User Registration</h2>

    <form method="POST">

        Username:<br>
        <input type="text" name="username"><br><br>

        Password:<br>
        <input type="password" name="password"><br><br>

        <button type="submit">Register</button>

    </form>
    """


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Input validation
        if not username or not password:
            return "<h3>Please enter Username and Password!</h3>"

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE username=?",
            (username,)
        )

        user = cursor.fetchone()

        conn.close()

        if user:

            stored_password = user[0]

            if bcrypt.checkpw(
                password.encode('utf-8'),
                stored_password
            ):
                return f"""
                <h2>Welcome, {username}!</h2>

                <a href='/logout'>
                    <button>Logout</button>
                </a>
                """

        return "<h3>Invalid Username or Password</h3>"

    return """
    <h2>Login</h2>

    <form method="POST">

        Username:<br>
        <input type="text" name="username"><br><br>

        Password:<br>
        <input type="password" name="password"><br><br>

        <button type="submit">Login</button>

    </form>
    """


@app.route('/logout')
def logout():
    return """
    <h2>You have been logged out.</h2>

    <a href='/login'>Login Again</a>
    """


if __name__ == '__main__':
    app.run(debug=True)