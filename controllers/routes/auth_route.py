import sqlite3
from flask import render_template, request, redirect, url_for, flash, session
from models.models import DB_PATH, init_db, add_user, get_user_by_email

# Initialize the database
init_db()

def auth_routes(app):
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            email = request.form['email']
            password = request.form['password']
            full_name = request.form['full_name']
            qualification = request.form['qualification']
            dob = request.form['dob']

            if email and password and full_name and qualification and dob:
                if add_user(email, password, full_name, qualification, dob):
                    flash('Registration successful!', 'success')
                    return redirect(url_for('login'))
                else:
                    flash('User already exists!', 'danger')
            else:
                flash('All fields are required!', 'danger')

        return render_template('register.html')
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form['email']
            password = request.form['password']

            if email and password:
                user = get_user_by_email(email)
                # print(user)
                if user and user[2] == password:  # Assuming user[3] is the password field
                    session['user_id'] = user[0]  # Store user ID in session
                    flash('Login successful!', 'success')
                    return redirect(url_for('user_dashboard'))  # Redirect to user dashboard
                else:
                    flash('Invalid email or password!', 'danger')
            else:
                flash('All fields are required!', 'danger')

        return render_template('login.html')
    
    @app.route('/logout')
    def logout():
        session.clear()
        flash('You have been logged out.', 'success')
        return redirect(url_for('home'))
def delete_chapter_from_db(chapter_id, db_path=DB_PATH):
    """Delete a chapter from the database by its ID."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM chapters WHERE id = ?', (chapter_id,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error:
        return False
    
