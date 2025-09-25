from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime, date
import logging

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'password'),
    'database': os.getenv('DB_NAME', 'library_db'),
    'port': os.getenv('DB_PORT', '5432')
}

def get_db_connection():
    """Get database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        logging.error(f"Database connection error: {e}")
        return None

def init_database():
    """Initialize database tables"""
    conn = get_db_connection()
    if not conn:
        return False
    
    try:
        cursor = conn.cursor()
        
        # Create authors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS authors (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                birth_date DATE,
                nationality VARCHAR(50),
                biography TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create books table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) NOT NULL,
                isbn VARCHAR(20) UNIQUE,
                author_id INTEGER REFERENCES authors(id) ON DELETE CASCADE,
                publication_date DATE,
                genre VARCHAR(50),
                pages INTEGER,
                available_copies INTEGER DEFAULT 1,
                total_copies INTEGER DEFAULT 1,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create members table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS members (
                id SERIAL PRIMARY KEY,
                first_name VARCHAR(50) NOT NULL,
                last_name VARCHAR(50) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                phone VARCHAR(20),
                address TEXT,
                membership_date DATE DEFAULT CURRENT_DATE,
                membership_type VARCHAR(20) DEFAULT 'regular',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create borrowings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS borrowings (
                id SERIAL PRIMARY KEY,
                book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
                member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
                borrow_date DATE DEFAULT CURRENT_DATE,
                due_date DATE,
                return_date DATE,
                status VARCHAR(20) DEFAULT 'borrowed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.Error as e:
        logging.error(f"Database initialization error: {e}")
        conn.rollback()
        conn.close()
        return False

# Routes for Books
@app.route('/')
def index():
    """Home page - show recent books and stats"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return render_template('index.html')
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Get recent books
        cursor.execute('''
            SELECT b.*, a.name as author_name 
            FROM books b 
            LEFT JOIN authors a ON b.author_id = a.id 
            ORDER BY b.created_at DESC 
            LIMIT 5
        ''')
        recent_books = cursor.fetchall()
        
        # Get stats
        cursor.execute('SELECT COUNT(*) as total_books FROM books')
        total_books = cursor.fetchone()['total_books']
        
        cursor.execute('SELECT COUNT(*) as total_authors FROM authors')
        total_authors = cursor.fetchone()['total_authors']
        
        cursor.execute('SELECT COUNT(*) as total_members FROM members')
        total_members = cursor.fetchone()['total_members']
        
        cursor.execute('SELECT COUNT(*) as borrowed_books FROM borrowings WHERE status = %s', ('borrowed',))
        borrowed_books = cursor.fetchone()['borrowed_books']
        
        cursor.close()
        conn.close()
        
        return render_template('index.html', 
                             recent_books=recent_books,
                             total_books=total_books,
                             total_authors=total_authors,
                             total_members=total_members,
                             borrowed_books=borrowed_books)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching data: {e}")
        flash('Error loading data', 'error')
        return render_template('index.html')

@app.route('/books')
def books():
    """List all books"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return render_template('books/list.html', books=[])
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('''
            SELECT b.*, a.name as author_name 
            FROM books b 
            LEFT JOIN authors a ON b.author_id = a.id 
            ORDER BY b.title
        ''')
        books = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return render_template('books/list.html', books=books)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching books: {e}")
        flash('Error loading books', 'error')
        return render_template('books/list.html', books=[])

@app.route('/books/new', methods=['GET', 'POST'])
def new_book():
    """Create new book"""
    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form.get('isbn', '')
        author_id = request.form.get('author_id')
        publication_date = request.form.get('publication_date')
        genre = request.form.get('genre', '')
        pages = request.form.get('pages')
        available_copies = request.form.get('available_copies', 1)
        total_copies = request.form.get('total_copies', 1)
        description = request.form.get('description', '')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection error', 'error')
            return redirect(url_for('new_book'))
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO books (title, isbn, author_id, publication_date, genre, pages, available_copies, total_copies, description)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ''', (title, isbn, author_id, publication_date, genre, pages, available_copies, total_copies, description))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Book added successfully!', 'success')
            return redirect(url_for('books'))
            
        except psycopg2.Error as e:
            logging.error(f"Error adding book: {e}")
            flash('Error adding book', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('new_book'))
    
    # GET request - show form
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return render_template('books/new.html', authors=[])
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT id, name FROM authors ORDER BY name')
        authors = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return render_template('books/new.html', authors=authors)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching authors: {e}")
        flash('Error loading authors', 'error')
        return render_template('books/new.html', authors=[])

@app.route('/books/<int:book_id>')
def view_book(book_id):
    """View book details"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('books'))
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('''
            SELECT b.*, a.name as author_name 
            FROM books b 
            LEFT JOIN authors a ON b.author_id = a.id 
            WHERE b.id = %s
        ''', (book_id,))
        book = cursor.fetchone()
        
        if not book:
            flash('Book not found', 'error')
            return redirect(url_for('books'))
        
        cursor.close()
        conn.close()
        
        return render_template('books/view.html', book=book)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching book: {e}")
        flash('Error loading book', 'error')
        return redirect(url_for('books'))

@app.route('/books/<int:book_id>/edit', methods=['GET', 'POST'])
def edit_book(book_id):
    """Edit book"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('books'))
    
    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form.get('isbn', '')
        author_id = request.form.get('author_id')
        publication_date = request.form.get('publication_date')
        genre = request.form.get('genre', '')
        pages = request.form.get('pages')
        available_copies = request.form.get('available_copies', 1)
        total_copies = request.form.get('total_copies', 1)
        description = request.form.get('description', '')
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE books 
                SET title=%s, isbn=%s, author_id=%s, publication_date=%s, genre=%s, pages=%s, 
                    available_copies=%s, total_copies=%s, description=%s
                WHERE id=%s
            ''', (title, isbn, author_id, publication_date, genre, pages, available_copies, total_copies, description, book_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Book updated successfully!', 'success')
            return redirect(url_for('view_book', book_id=book_id))
            
        except psycopg2.Error as e:
            logging.error(f"Error updating book: {e}")
            flash('Error updating book', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('edit_book', book_id=book_id))
    
    # GET request - show edit form
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT id, name FROM authors ORDER BY name')
        authors = cursor.fetchall()
        
        cursor.execute('SELECT * FROM books WHERE id = %s', (book_id,))
        book = cursor.fetchone()
        
        if not book:
            flash('Book not found', 'error')
            return redirect(url_for('books'))
        
        cursor.close()
        conn.close()
        
        return render_template('books/edit.html', book=book, authors=authors)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching book data: {e}")
        flash('Error loading book data', 'error')
        return redirect(url_for('books'))

@app.route('/books/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """Delete book"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('books'))
    
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM books WHERE id = %s', (book_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Book deleted successfully!', 'success')
        return redirect(url_for('books'))
        
    except psycopg2.Error as e:
        logging.error(f"Error deleting book: {e}")
        flash('Error deleting book', 'error')
        conn.rollback()
        conn.close()
        return redirect(url_for('books'))

# Routes for Authors
@app.route('/authors')
def authors():
    """List all authors"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return render_template('authors/list.html', authors=[])
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM authors ORDER BY name')
        authors = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return render_template('authors/list.html', authors=authors)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching authors: {e}")
        flash('Error loading authors', 'error')
        return render_template('authors/list.html', authors=[])

@app.route('/authors/new', methods=['GET', 'POST'])
def new_author():
    """Create new author"""
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form.get('birth_date')
        nationality = request.form.get('nationality', '')
        biography = request.form.get('biography', '')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection error', 'error')
            return redirect(url_for('new_author'))
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO authors (name, birth_date, nationality, biography)
                VALUES (%s, %s, %s, %s)
            ''', (name, birth_date, nationality, biography))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Author added successfully!', 'success')
            return redirect(url_for('authors'))
            
        except psycopg2.Error as e:
            logging.error(f"Error adding author: {e}")
            flash('Error adding author', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('new_author'))
    
    return render_template('authors/new.html')

@app.route('/authors/<int:author_id>')
def view_author(author_id):
    """View author details"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('authors'))
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM authors WHERE id = %s', (author_id,))
        author = cursor.fetchone()
        
        if not author:
            flash('Author not found', 'error')
            return redirect(url_for('authors'))
        
        # Get author's books
        cursor.execute('SELECT * FROM books WHERE author_id = %s ORDER BY title', (author_id,))
        books = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('authors/view.html', author=author, books=books)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching author: {e}")
        flash('Error loading author', 'error')
        return redirect(url_for('authors'))

@app.route('/authors/<int:author_id>/edit', methods=['GET', 'POST'])
def edit_author(author_id):
    """Edit author"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('authors'))
    
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form.get('birth_date')
        nationality = request.form.get('nationality', '')
        biography = request.form.get('biography', '')
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE authors 
                SET name=%s, birth_date=%s, nationality=%s, biography=%s
                WHERE id=%s
            ''', (name, birth_date, nationality, biography, author_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Author updated successfully!', 'success')
            return redirect(url_for('view_author', author_id=author_id))
            
        except psycopg2.Error as e:
            logging.error(f"Error updating author: {e}")
            flash('Error updating author', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('edit_author', author_id=author_id))
    
    # GET request - show edit form
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM authors WHERE id = %s', (author_id,))
        author = cursor.fetchone()
        
        if not author:
            flash('Author not found', 'error')
            return redirect(url_for('authors'))
        
        cursor.close()
        conn.close()
        
        return render_template('authors/edit.html', author=author)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching author data: {e}")
        flash('Error loading author data', 'error')
        return redirect(url_for('authors'))

@app.route('/authors/<int:author_id>/delete', methods=['POST'])
def delete_author(author_id):
    """Delete author"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('authors'))
    
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM authors WHERE id = %s', (author_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Author deleted successfully!', 'success')
        return redirect(url_for('authors'))
        
    except psycopg2.Error as e:
        logging.error(f"Error deleting author: {e}")
        flash('Error deleting author', 'error')
        conn.rollback()
        conn.close()
        return redirect(url_for('authors'))

# Routes for Members
@app.route('/members')
def members():
    """List all members"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return render_template('members/list.html', members=[])
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM members ORDER BY last_name, first_name')
        members = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return render_template('members/list.html', members=members)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching members: {e}")
        flash('Error loading members', 'error')
        return render_template('members/list.html', members=[])

@app.route('/members/new', methods=['GET', 'POST'])
def new_member():
    """Create new member"""
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')
        membership_type = request.form.get('membership_type', 'regular')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection error', 'error')
            return redirect(url_for('new_member'))
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO members (first_name, last_name, email, phone, address, membership_type)
                VALUES (%s, %s, %s, %s, %s, %s)
            ''', (first_name, last_name, email, phone, address, membership_type))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Member added successfully!', 'success')
            return redirect(url_for('members'))
            
        except psycopg2.Error as e:
            logging.error(f"Error adding member: {e}")
            flash('Error adding member', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('new_member'))
    
    return render_template('members/new.html')

@app.route('/members/<int:member_id>')
def view_member(member_id):
    """View member details"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('members'))
    
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM members WHERE id = %s', (member_id,))
        member = cursor.fetchone()
        
        if not member:
            flash('Member not found', 'error')
            return redirect(url_for('members'))
        
        # Get member's borrowings
        cursor.execute('''
            SELECT b.*, bk.title as book_title, bk.isbn
            FROM borrowings b
            JOIN books bk ON b.book_id = bk.id
            WHERE b.member_id = %s
            ORDER BY b.borrow_date DESC
        ''', (member_id,))
        borrowings = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return render_template('members/view.html', member=member, borrowings=borrowings)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching member: {e}")
        flash('Error loading member', 'error')
        return redirect(url_for('members'))

@app.route('/members/<int:member_id>/edit', methods=['GET', 'POST'])
def edit_member(member_id):
    """Edit member"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('members'))
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form.get('phone', '')
        address = request.form.get('address', '')
        membership_type = request.form.get('membership_type', 'regular')
        
        try:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE members 
                SET first_name=%s, last_name=%s, email=%s, phone=%s, address=%s, membership_type=%s
                WHERE id=%s
            ''', (first_name, last_name, email, phone, address, membership_type, member_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Member updated successfully!', 'success')
            return redirect(url_for('view_member', member_id=member_id))
            
        except psycopg2.Error as e:
            logging.error(f"Error updating member: {e}")
            flash('Error updating member', 'error')
            conn.rollback()
            conn.close()
            return redirect(url_for('edit_member', member_id=member_id))
    
    # GET request - show edit form
    try:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute('SELECT * FROM members WHERE id = %s', (member_id,))
        member = cursor.fetchone()
        
        if not member:
            flash('Member not found', 'error')
            return redirect(url_for('members'))
        
        cursor.close()
        conn.close()
        
        return render_template('members/edit.html', member=member)
        
    except psycopg2.Error as e:
        logging.error(f"Error fetching member data: {e}")
        flash('Error loading member data', 'error')
        return redirect(url_for('members'))

@app.route('/members/<int:member_id>/delete', methods=['POST'])
def delete_member(member_id):
    """Delete member"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection error', 'error')
        return redirect(url_for('members'))
    
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM members WHERE id = %s', (member_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Member deleted successfully!', 'success')
        return redirect(url_for('members'))
        
    except psycopg2.Error as e:
        logging.error(f"Error deleting member: {e}")
        flash('Error deleting member', 'error')
        conn.rollback()
        conn.close()
        return redirect(url_for('members'))

if __name__ == '__main__':
    # Initialize database on startup
    if init_database():
        print("Database initialized successfully!")
    else:
        print("Failed to initialize database!")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
