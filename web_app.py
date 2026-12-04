import os
import argparse
import json
import math
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from bisection import bisection_method
from newton_raphson import newton_raphson_with_history
from polynomial import calculate_polynomial
from presets import PRESETS

STATIC = Path(__file__).resolve().parent / 'static'
MAX_ITERATIONS = 10000


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f'{label} must be a finite number.')
    try:
        x = float(value)
    except (ValueError, TypeError, OverflowError):
        raise ValueError(f'{label} must be a finite number.') from None
    if not math.isfinite(x):
        raise ValueError(f'{label} must be a finite number.')
    return x


def solve(data):
    if not isinstance(data, dict):
        raise ValueError('Expected an object containing calculation settings.')
    method = data.get('method')
    if method not in ('bisection', 'newton'):
        raise ValueError('Select a numerical method.')
    degree = data.get('degree')
    if type(degree) is not int or degree not in (1, 2, 3):
        raise ValueError('Select a valid equation degree.')
    raw = data.get('coefficients')
    if not isinstance(raw, list) or len(raw) != degree+1:
        raise ValueError('Enter all coefficients for the selected degree.')
    coeffs = [number(v, 'Coefficient '+letter) for letter,v in zip('abcd', raw)]
    if coeffs[0] == 0:
        raise ValueError('Leading coefficient cannot be zero.')
    tol = number(data.get('tolerance'), 'Tolerance')
    if tol <= 0:
        raise ValueError('Tolerance must be greater than zero.')
    limit = number(data.get('max_iterations'), 'Maximum iterations')
    if not limit.is_integer() or not 1 <= limit <= MAX_ITERATIONS:
        raise ValueError(f'Maximum iterations must be a whole number from 1 to {MAX_ITERATIONS:,}.')
    limit = int(limit)
    if method == 'bisection':
        lo = number(data.get('lower'), 'Lower bound')
        hi = number(data.get('upper'), 'Upper bound')
        if lo >= hi:
            raise ValueError('Upper bound must be greater than lower bound.')
        # Reject non-finite endpoint arithmetic before calling the original solver.
        if not all(math.isfinite(calculate_polynomial(coeffs,x)) for x in (lo,hi)):
            raise ArithmeticError('Endpoint evaluation exceeds the supported numerical range.')
        result = bisection_method(coeffs, lo, hi, tol, limit)
        status = 'Successful' if result['success'] else 'Unsuccessful'
        settings = {'lower':lo, 'upper':hi}
    else:
        guess = number(data.get('guess'), 'Initial guess')
        x,count,ok,reason,history = newton_raphson_with_history(coeffs,guess,tol,limit)
        result = {'root':x,'residual':abs(calculate_polynomial(coeffs,x)), 'iterations':count,'success':ok,'reason':reason,'history':history}
        status = 'Converged' if ok else 'Did not converge'
        settings = {'guess':guess}
    # JSON cannot safely represent NaN or infinity. Reject overflow rather than displaying a false root.
    result.update(method=method,coefficients=coeffs,status=status,settings=settings,tolerance=tol,max_iterations=limit)
    try:
        json.dumps(result, allow_nan=False)
    except (ValueError, OverflowError):
        raise ArithmeticError('Calculation exceeded the supported numerical range.') from None
    return result


class Handler(BaseHTTPRequestHandler):
    def send_data(self, data, content_type, status=200):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, obj, status=200):
        self.send_data(json.dumps(obj, allow_nan=False).encode('utf-8'), 'application/json; charset=utf-8', status)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/api/presets':
            return self.send_json(PRESETS)
        if path == '/api/health':
            return self.send_json({'status':'ready'})
        if path in ('/', '/index.html'):
            path = '/static/index.html'
        if not path.startswith('/static/'):
            return self.send_error(404)
        file = (STATIC / path.removeprefix('/static/')).resolve()
        if not file.is_relative_to(STATIC) or not file.is_file():
            return self.send_error(404)
        ctype = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
        if file.suffix in ('.js','.css','.html','.json'):
            ctype += '; charset=utf-8'
        self.send_data(file.read_bytes(),ctype)

    def do_POST(self):
        if urlsplit(self.path).path != '/api/solve':
            return self.send_error(404)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 16384:
                raise ValueError('Invalid request size.')
            data = json.loads(self.rfile.read(size))
            return self.send_json(solve(data))
        except (ValueError, TypeError, OverflowError, ArithmeticError) as exc:
            return self.send_json({'error': str(exc) or 'Numerical calculation error.'}, 400)



def main():
    parser = argparse.ArgumentParser(
        description='Numerical Root Finder — web application'
    )

    hosted = 'PORT' in os.environ

    parser.add_argument(
        '--port',
        type=int,
        default=int(os.environ.get('PORT', 8000))
    )

    parser.add_argument(
        '--host',
        default='0.0.0.0' if hosted else '127.0.0.1'
    )

    args = parser.parse_args()

    server = ThreadingHTTPServer(
        (args.host, args.port), Handler
    )

    print(
        f'Numerical Root Finder running at http://{args.host}:{args.port}',
        flush=True
    )

    print('Press Ctrl+C to stop the server.', flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
