from flask import Blueprint, render_template, request, abort, redirect
from sqlalchemy import or_, and_
from werkzeug.security import check_password_hash, generate_password_hash
from db import db
from db.models import users, articles, Logs
from flask_login import login_user, login_required, current_user, logout_user

lab9 = Blueprint('lab9', __name__)


@lab9.route('/lab9/')
def lab():
    return render_template('lab9/lab9.html')