from flask import Flask, render_template
from controllers.routes.admin_route import admin_routes
from controllers.routes.auth_route import auth_routes
from controllers.routes.user_route import user_routes

app = Flask(__name__)
app.secret_key = 'your_secret_key' 

# Register routes from routes.py

@app.route('/')
def home():
    return render_template('home.html')
auth_routes(app)
admin_routes(app)
user_routes(app)
if __name__ == '__main__':
    app.run(debug=True)