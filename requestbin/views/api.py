import json
import re
import base64
from flask import session, make_response, request, render_template
from flask_login import current_user
from requestbin import app
from requestbin.database import db

class BytesEncoder(json.JSONEncoder):
    def default(self, o):
        if isinstance(o, bytes):
            return base64.b64encode(o).decode("ascii")
        else:
            return super().default(o)
        

def _response(object, code=200):
    jsonp = request.args.get('jsonp')
    if jsonp:
        if not re.fullmatch(r'[A-Za-z_$][\w$.]*', jsonp):
            return make_response('Invalid callback name', 400)
        resp = make_response('%s(%s)' % (jsonp, json.dumps(object, cls=BytesEncoder)), 200)
        resp.headers['Content-Type'] = 'text/javascript'
    else:
        resp = make_response(json.dumps(object, cls=BytesEncoder), code)
        resp.headers['Content-Type'] = 'application/json'
        resp.headers['Access-Control-Allow-Origin'] = '*'
    return resp


def _lookup(name):
    """Return (bin, None), or (None, error response)"""
    try:
        bin = db.lookup_bin(name)
    except KeyError:
        return None, _response({'error': "Bin not found"}, 404)
    if bin.private and session.get(bin.name) != bin.secret_key:
        return None, _response({'error': "Private bin"}, 403)
    return bin, None


def _name_error(name):
    """Explain why a custom bin name cannot be used, or return None"""
    if not re.fullmatch(r'[A-Za-z0-9_~-][A-Za-z0-9._~/-]{0,99}', name):
        return 'Use up to 100 letters, numbers, dots, dashes and underscores'
    # A bin named like one of the app's own pages could never be reached
    taken = {rule.rule.split('/')[1] for rule in app.url_map.iter_rules()}
    taken |= {'static', 'socket.io', 'favicon.ico', 'robots.txt'}
    if name.split('/')[0] in taken:
        return 'This name is reserved'
    return None


@app.endpoint('api.bins')
def bins():
    """Create a new bin - requires authentication"""
    if not current_user.is_authenticated:
        return _response({'error': 'Please log in'}, 401)
    if not current_user.is_approved:
        return _response({'error': 'Your account is pending approval'}, 403)
    
    private = request.form.get('private') in ['true', 'on']
    custom_name = request.form.get('custom_name') or None
    if custom_name:
        error = _name_error(custom_name)
        if error:
            return _response({'error': error}, 400)
    try:
        bin = db.create_bin(private, custom_name, owner_email=current_user.email)
    except ValueError as e:
        return _response({'error': str(e)}, 409)
    if bin.private:
        session[bin.name] = bin.secret_key
    return _response(bin.to_dict())


@app.endpoint('api.bin')
def bin(name):
    bin, error = _lookup(name)
    if error:
        return error

    return _response(bin.to_dict())


@app.endpoint('api.requests')
def requests(bin):
    bin, error = _lookup(bin)
    if error:
        return error

    return _response([r.to_dict() for r in bin.requests])


@app.endpoint('api.request')
def request_(bin, name):
    bin, error = _lookup(bin)
    if error:
        return error

    for req in bin.requests:
        if req.id == name:
            return _response(req.to_dict())

    return _response({'error': "Request not found"}, 404)


@app.endpoint('api.stats')
def stats():
    stats = {
        'bin_count': db.count_bins(),
        'request_count': db.count_requests(),
        'avg_req_size_kb': db.avg_req_size(), }
    resp = make_response(json.dumps(stats), 200)
    resp.headers['Content-Type'] = 'application/json'
    return resp
