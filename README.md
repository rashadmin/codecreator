# CodeCreator

> A Flask web application that serves as an application factory, responsible for creating and configuring the Flask app instance and registering blueprints.

## 🧠 Overview

CodeCreator is a Flask-based web application designed with an application factory pattern. Its primary purpose is to provide a centralized and organized way to set up the Flask application, manage configuration, and register modular components using Flask Blueprints. This approach promotes maintainability and scalability for the web application.

## 🔨 What I Built

The core of this project is the Flask application factory. This factory is responsible for:

- **Application Instance Creation**: Generating and configuring the Flask application instance.
- **Configuration Loading**: Handling the loading of application configurations.
- **Blueprint Registration**: Registering various Flask Blueprints, which allows for a modular and organized structure of the application's routes and functionalities.

## 💭 Thought Process

I adopted the application factory pattern to ensure a clean and scalable architecture for the Flask application. This decision was made to facilitate easier testing, management of different environments (e.g., development, production), and the modularization of features using Flask Blueprints. While database initialization is currently commented out, the structure allows for straightforward integration of a database in the future without significant refactoring. The use of blueprints makes it simple to add new features as independent modules, keeping the codebase organized and understandable.

## 🛠️ Tools & Tech Stack

| Layer     | Technology      |
|-----------|-----------------|
| Framework | Flask           |
| Extension | Flask Blueprint |

## 🚀 Getting Started

### Prerequisites
- Python 3.x

### Installation

```bash
git clone https://github.rashadmin/codecreator.git
cd codecreator
pip install Flask
```

### Run

```bash
# Assuming you have a file that calls the create_app() function,
# for example, a run.py file:
# from app import create_app
# app = create_app()
# if __name__ == '__main__':
#     app.run(debug=True)

export FLASK_APP=app
flask run
```

## 📖 Usage

This project sets up the foundation for a Flask application. Developers can extend it by creating new blueprints and registering them within the `create_app` function in `app/__init__.py`.

### Example: Adding a new blueprint

```python
# In app/__init__.py
from flask import Flask, Blueprint

def create_app():
    app = Flask(__name__)
    # ... configuration ...

    from .main import main_bp
    app.register_blueprint(main_bp)

    return app

# In app/main.py
from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return "Hello from CodeCreator!"
```

## 📚 Resources

- [Flask Documentation](https://flask.palletsprojects.com/en/latest/)

## 📄 License

MIT © [rashadmin](https://github.com/rashadmin)