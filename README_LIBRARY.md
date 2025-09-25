# Library Management System

A comprehensive library management system built with Flask and PostgreSQL, featuring full CRUD operations for books, authors, and members.

## Features

- **Books Management**: Add, edit, view, and delete books with details like ISBN, genre, publication date, and availability
- **Authors Management**: Manage author information including biography, nationality, and birth date
- **Members Management**: Handle library members with contact information and membership types
- **Dashboard**: Overview of library statistics and recent additions
- **Responsive Design**: Modern, mobile-friendly interface using Bootstrap 5
- **Database Integration**: PostgreSQL with automatic table creation

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: PostgreSQL
- **Frontend**: HTML5, CSS3, Bootstrap 5, Font Awesome
- **WSGI Server**: Gunicorn
- **Containerization**: Docker & Docker Compose

## Quick Start with Docker Compose

1. **Clone and navigate to the project directory**
   ```bash
   cd /home/ritesh/Documents/spring\ boot/URLSHORTNER_1.0
   ```

2. **Start the application**
   ```bash
   docker-compose up --build
   ```

3. **Access the application**
   - Open your browser and go to `http://localhost:8000`
   - The database will be automatically initialized with required tables

## Manual Setup (Without Docker)

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- pip

### Installation Steps

1. **Install dependencies**
   ```bash
   pip install -r requirement.txt
   ```

2. **Set up PostgreSQL database**
   ```sql
   CREATE DATABASE library_db;
   CREATE USER postgres WITH PASSWORD 'password';
   GRANT ALL PRIVILEGES ON DATABASE library_db TO postgres;
   ```

3. **Configure environment variables** (optional)
   ```bash
   export DB_HOST=localhost
   export DB_USER=postgres
   export DB_PASSWORD=password
   export DB_NAME=library_db
   export DB_PORT=5432
   ```

4. **Run the application**
   ```bash
   python library_app.py
   ```

5. **Access the application**
   - Open your browser and go to `http://localhost:5000`

## Database Schema

The application automatically creates the following tables:

### Authors Table
- `id` (Primary Key)
- `name` (Required)
- `birth_date`
- `nationality`
- `biography`
- `created_at`

### Books Table
- `id` (Primary Key)
- `title` (Required)
- `isbn` (Unique)
- `author_id` (Foreign Key to Authors)
- `publication_date`
- `genre`
- `pages`
- `available_copies`
- `total_copies`
- `description`
- `created_at`

### Members Table
- `id` (Primary Key)
- `first_name` (Required)
- `last_name` (Required)
- `email` (Required, Unique)
- `phone`
- `address`
- `membership_date`
- `membership_type`
- `created_at`

### Borrowings Table
- `id` (Primary Key)
- `book_id` (Foreign Key to Books)
- `member_id` (Foreign Key to Members)
- `borrow_date`
- `due_date`
- `return_date`
- `status`
- `created_at`

## API Endpoints

### Books
- `GET /books` - List all books
- `GET /books/new` - Show add book form
- `POST /books/new` - Create new book
- `GET /books/<id>` - View book details
- `GET /books/<id>/edit` - Show edit book form
- `POST /books/<id>/edit` - Update book
- `POST /books/<id>/delete` - Delete book

### Authors
- `GET /authors` - List all authors
- `GET /authors/new` - Show add author form
- `POST /authors/new` - Create new author
- `GET /authors/<id>` - View author details
- `GET /authors/<id>/edit` - Show edit author form
- `POST /authors/<id>/edit` - Update author
- `POST /authors/<id>/delete` - Delete author

### Members
- `GET /members` - List all members
- `GET /members/new` - Show add member form
- `POST /members/new` - Create new member
- `GET /members/<id>` - View member details
- `GET /members/<id>/edit` - Show edit member form
- `POST /members/<id>/edit` - Update member
- `POST /members/<id>/delete` - Delete member

## Usage Guide

### Adding Books
1. Navigate to "Books" → "Add Book"
2. Fill in the book details (title is required)
3. Select an author from the dropdown or add a new one
4. Set the number of copies available
5. Click "Add Book"

### Managing Authors
1. Go to "Authors" → "Add Author"
2. Enter author information
3. Add biography and other details
4. Save the author

### Managing Members
1. Visit "Members" → "Add Member"
2. Enter member contact information
3. Select membership type
4. Save the member

### Dashboard
The home page provides:
- Library statistics (total books, authors, members, borrowed books)
- Recent books added
- Quick action buttons
- Overview of library status

## Development

### Project Structure
```
├── library_app.py          # Main Flask application
├── templates/              # HTML templates
│   ├── base.html          # Base template
│   ├── index.html         # Dashboard
│   ├── books/             # Book-related templates
│   ├── authors/           # Author-related templates
│   └── members/           # Member-related templates
├── static/
│   └── css/
│       └── library.css    # Custom styles
├── requirement.txt        # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
└── README_LIBRARY.md     # This file
```

### Adding New Features
1. Create new routes in `library_app.py`
2. Add corresponding templates in the `templates/` directory
3. Update the navigation in `base.html` if needed
4. Add any new CSS styles to `static/css/library.css`

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check database credentials in environment variables
   - Verify database exists

2. **Port Already in Use**
   - Change the port in `docker-compose.yml` or use `-p` flag with docker run
   - Kill existing processes using the port

3. **Permission Errors**
   - Ensure proper file permissions
   - Check Docker volume mounts

### Logs
- View application logs: `docker-compose logs web`
- View database logs: `docker-compose logs db`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.
