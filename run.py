from app import create_app, db
from app.models import User, Book, Member, Transaction, Reservation
from werkzeug.security import generate_password_hash
from datetime import datetime, date

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Book=Book,
                Member=Member, Transaction=Transaction,
                Reservation=Reservation)


def seed_database():
    """Seed the database with initial admin user and sample data."""
    with app.app_context():
        db.create_all()

        # Create admin user if not exists
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                email='admin@library.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)

        # Create a sample member user
        if not User.query.filter_by(username='john_doe').first():
            member_user = User(
                username='john_doe',
                email='john@example.com',
                role='member'
            )
            member_user.set_password('member123')
            db.session.add(member_user)
            db.session.flush()

            member = Member(
                user_id=member_user.id,
                name='John Doe',
                email='john@example.com',
                phone='9876543210',
                address='123 Main Street, City'
            )
            db.session.add(member)

        # Add sample books
        sample_books = [
            Book(title='The Great Gatsby', author='F. Scott Fitzgerald',
                 isbn='978-0743273565', genre='Classic Fiction',
                 total_copies=3, available_copies=3, published_year=1925),
            Book(title='To Kill a Mockingbird', author='Harper Lee',
                 isbn='978-0061935466', genre='Literary Fiction',
                 total_copies=2, available_copies=2, published_year=1960),
            Book(title='Introduction to Algorithms', author='Thomas H. Cormen',
                 isbn='978-0262033848', genre='Computer Science',
                 total_copies=4, available_copies=4, published_year=2009),
            Book(title='Clean Code', author='Robert C. Martin',
                 isbn='978-0132350884', genre='Software Engineering',
                 total_copies=2, available_copies=2, published_year=2008),
            Book(title='The Pragmatic Programmer', author='Andrew Hunt',
                 isbn='978-0135957059', genre='Software Engineering',
                 total_copies=2, available_copies=2, published_year=2019),
            Book(title='Design Patterns', author='Gang of Four',
                 isbn='978-0201633610', genre='Computer Science',
                 total_copies=1, available_copies=1, published_year=1994),
            Book(title='1984', author='George Orwell',
                 isbn='978-0451524935', genre='Dystopian Fiction',
                 total_copies=3, available_copies=3, published_year=1949),
            Book(title='Database System Concepts', author='Abraham Silberschatz',
                 isbn='978-0078022159', genre='Computer Science',
                 total_copies=2, available_copies=2, published_year=2019),
        ]
        for book in sample_books:
            if not Book.query.filter_by(isbn=book.isbn).first():
                db.session.add(book)

        db.session.commit()
        print("✅ Database seeded successfully.")
        print("   Admin  → username: admin     | password: admin123")
        print("   Member → username: john_doe  | password: member123")


if __name__ == '__main__':
    seed_database()
    app.run(debug=True)
