from flask import Blueprint, render_template, request, redirect, session
import psycopg2
from psycopg2.extras  import RealDictCursor
from werkzeug.security import check_password_hash, generate_password_hash
lab6 = Blueprint('lab6', __name__)

@lab6.route('/lab6')
def main():
    return render_template('lab6/lab6.html')