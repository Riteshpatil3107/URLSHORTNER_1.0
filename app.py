from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from hashids import Hashids

app = Flask(__name__)

#mysql config
db_config = {
    'host' : 'localhost',
    'user' : 'root',
    'password' : '1234',
    'database' : 'urldatabase'
}

# initialize Hashids with salts
hashids = Hashids(salt='asdfghjkl', min_length=6)

# function to connect to db
def get_db_connection():
    conn = mysql.connector.connect(**db_config)
    return conn

# home route to display the form
@app.route("/", methods=['GET', 'POST'])
def Home():
    if request.method == 'POST':
        long_url = request.form['long_url']

        conn = get_db_connection()
        cursor = conn.cursor()

        # insert long url in the db
        cursor.execute('INSERT INTO url (long_url) VALUES (%s)', (long_url,))
        conn.commit()

        url_id = cursor.lastrowid;

        # generate unique short code
        short_code = hashids.encode(url_id);

        # update Record with short code for that long_url
        cursor.execute('UPDATE url SET short_code = %s WHERE id = %s', (short_code, url_id))
        conn.commit()

        cursor.close()

        short_url = request.host_url + short_code
        return render_template('index.html', short_url = short_url)
    
    return render_template('index.html')


# redirect from short to long_url version
@app.route('/<short_code>')
def redirect_to_long_url(short_code):
    conn = get_db_connection()
    cursor = conn.cursor()

    decoded = hashids.decode(short_code)
    if decoded:
        url_id = decoded[0]
        cursor.execute('SELECT long_url FROM url WHERE id = %s', (url_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result:
            return redirect(result[0])

    cursor.close()
    conn.close()
    return "URL not found", 404 

if __name__ == "__main__":
    app.run(debug=True)
    