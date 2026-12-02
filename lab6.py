from flask import Blueprint, render_template, request, session
import psycopg2
from psycopg2.extras import RealDictCursor

lab6 = Blueprint('lab6', __name__)


def db_connect():
    conn = psycopg2.connect(
        host='127.0.0.1',
        database='nikita_baykov_knowledge_base',
        user='nikita_baykov_knowledge_base',
        password='123'
    )
    cur = conn.cursor(cursor_factory=RealDictCursor)
    return conn, cur


def db_close(conn, cur):
    conn.commit()
    cur.close()
    conn.close()


def jsonrpc_error(code, message, req_id=None):
    return {
        'jsonrpc': '2.0',
        'error': {
            'code': code,
            'message': message
        },
        'id': req_id
    }


@lab6.route('/lab6')
def main():
    return render_template('lab6/lab6.html')


@lab6.route('/lab6/json-rpc-api/', methods=['POST'])
def api():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or data.get('jsonrpc') != '2.0' or 'method' not in data:
        req_id = data.get('id') if isinstance(data, dict) else None
        return jsonrpc_error(-32600, 'Invalid Request', req_id)

    req_id = data.get('id')
    method = data['method']
    login = session.get('login')

    if method == 'info':
        conn, cur = db_connect()
        cur.execute("SELECT number, COALESCE(tenant, '') AS tenant, price FROM offices ORDER BY number;")
        offices = cur.fetchall()
        db_close(conn, cur)

        return {
            'jsonrpc': '2.0',
            'result': {
                'offices': offices,
                'login': login
            },
            'id': req_id
        }

    if not login:
        return jsonrpc_error(-32001, 'Unauthorized', req_id)

    if method in ('booking', 'cancellation'):
        office_number = data.get('params')

        # В Python isinstance(True, int) == True, поэтому явно исключаем bool
        if type(office_number) is not int or not (1 <= office_number <= 10):
            return jsonrpc_error(-32602, 'Invalid params: office number must be an integer between 1 and 10', req_id)

        conn, cur = db_connect()
        cur.execute("SELECT number, COALESCE(tenant, '') AS tenant, price FROM offices WHERE number = %s;", (office_number,))
        office = cur.fetchone()

        if not office:
            db_close(conn, cur)
            return jsonrpc_error(-32602, 'Invalid params: office does not exist', req_id)

        if method == 'booking':
            if office['tenant'] != '':
                db_close(conn, cur)
                return jsonrpc_error(-32002, 'Already booked', req_id)

            cur.execute("UPDATE offices SET tenant = %s WHERE number = %s;", (login, office_number))
            db_close(conn, cur)
            return {
                'jsonrpc': '2.0',
                'result': 'success',
                'id': req_id
            }

        if method == 'cancellation':
            if office['tenant'] == '':
                db_close(conn, cur)
                return jsonrpc_error(-32003, 'Office is not booked', req_id)

            if office['tenant'] != login:
                db_close(conn, cur)
                return jsonrpc_error(-32004, "Cannot cancel someone else's booking", req_id)

            cur.execute("UPDATE offices SET tenant = NULL WHERE number = %s;", (office_number,))
            db_close(conn, cur)
            return {
                'jsonrpc': '2.0',
                'result': 'success',
                'id': req_id
            }

    return jsonrpc_error(-32601, 'Method not found', req_id)